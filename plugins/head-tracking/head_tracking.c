/*
 * X-Plane Head Tracking, for X-Plane 12: moves the pilot's head with the pose that opentrack publishes.
 *
 * opentrack's own X-Plane plugin overwrites the head position and angles on every frame, so while it runs the
 * W key, the view hat, the yoke mode dial and the default view scripts stop working. This plugin keeps the view
 * that the pilot chose (the base) and adds the pose to it. X-Plane treats the two halves of the view differently:
 *
 *   position   A write counts at once. The pose is added in the flight loop and taken out again after the 3-D view
 *              is drawn, so keys and scripts always read and move the base.
 *   angles     A write counts only when the camera moves later in the frame, and it cancels any other change made
 *              in between. So the plugin stops writing while something else turns the view (a view command, or the
 *              right mouse button), and then takes the result as the new base.
 *
 * It opens opentrack when it is turned on, starts by itself when a pose arrives and glides back to the base when
 * opentrack stops.
 *
 * When it is turned on, a notice asks the pilot to look straight ahead. The view waits until the head has been still
 * for a moment, and that pose becomes the neutral one.
 *
 * opentrack sends the head pose without its own mapping curves. The curves are in curves.txt and are applied here, after
 * the neutral pose is taken out, so centering also brings the dead zone and the gentle part of the curves along.
 *
 * The pose is also smoothed here and not in opentrack: slow changes, which are mostly noise from the webcam, are held
 * back, and fast ones go through (a One Euro filter).
 *
 *   custom/head_tracking/toggle   turn it on or off (also in the Plugins menu)
 *   custom/head_tracking/center   make the current head pose the neutral one
 *   custom/head_tracking/active   dataref, 1 while a pose is being applied
 */
#include <fcntl.h>
#include <math.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#define GL_SILENCE_DEPRECATION
#include <ApplicationServices/ApplicationServices.h>
#include <OpenGL/gl.h>

#define XPLM200
#define XPLM210
#define XPLM300
#define XPLM301
#include "XPLMDataAccess.h"
#include "XPLMDisplay.h"
#include "XPLMGraphics.h"
#include "XPLMMenus.h"
#include "XPLMPlugin.h"
#include "XPLMProcessing.h"
#include "XPLMUtilities.h"

#define SHM_NAME "/facetracknoir-wine-shm" /* the "opentrackclient" output of opentrack */
#define OPENTRACK_ID "com.github.opentrack"
#define RETRY_S 1.0f                       /* how often to look for opentrack */
#define STALE_S 2.0f                       /* same pose for this long: opentrack stopped or lost the face */
#define SPEED_HZ 1.0                       /* smoothing of the speed that opens the filter */
#define BLEND_S 0.6f                       /* glide in and out */
#define YIELD_S 0.1f                       /* time for a view command to turn the view */
#define REWATCH_S 2.0f                     /* time for the scripts of a new aircraft to start */
#define STILL_S 2.0f                       /* hold the head still for this long to center */
#define STILL_DEG 2.0                      /* and within these limits */
#define STILL_CM 2.0
#define LOST_S 10.0f                       /* hide the notice when there is no face for this long */
#define DONE_S 6.0f                        /* leave the notice up after centering, long enough to read the tip */
#define VERSION "1.2.0"
#define NOTICE_W 520 /* pixels, before X-Plane's own interface scale */
#define NOTICE_PAD 20
#define NOTICE_SHARP 2 /* image pixels per pixel, for scaled screens */
#define TITLE_PX 18
#define TEXT_PX 16
#define VIEW_3D_COCKPIT 1026

enum { X, Y, Z, PSI, THE, PHI, AXES, ANGLES = PSI };

/* Order in opentrack's shared memory: x, y, z in mm, then yaw, pitch, roll in radians. */
static const double SCALE[AXES] = {0.1, 0.1, 0.1, 180.0 / M_PI, 180.0 / M_PI, 180.0 / M_PI}; /* to cm and degrees */

/* Smoothing for each axis: the cutoff in Hz while the head is still, and how much each unit of speed (cm/s or degrees/s)
 * adds to it. Tuned on a recording of a real head with the C922. Pitch is the noisiest axis of the face tracker. */
static const struct {
    double still, speed;
} FILTER[AXES] = {{0.4, 0.08}, {0.4, 0.08}, {0.4, 0.08}, {0.4, 0.08}, {0.28, 0.08}, {0.4, 0.08}};
static double smoothing = 1; /* from curves.txt: higher is steadier and slower */

/* Head movement to view movement: the curve for each direction of each axis. Roll has none, so the horizon is level. */
#define MAX_POINTS 12
typedef struct {
    const char *name;
    int count; /* the first point is the end of the dead zone */
    double x[MAX_POINTS], y[MAX_POINTS], slope[MAX_POINTS];
} curve_t;
enum { YAW, UP, DOWN, SIDEWAYS, VERTICAL, FORWARD, BACK, CURVES };
static curve_t curves[CURVES] = {[YAW] = {.name = "yaw"},           [UP] = {.name = "up"},
                                 [DOWN] = {.name = "down"},         [SIDEWAYS] = {.name = "sideways"},
                                 [VERTICAL] = {.name = "vertical"}, [FORWARD] = {.name = "forward"},
                                 [BACK] = {.name = "back"}};
static const struct {
    int positive, negative;
    double unit; /* from the curve's unit to X-Plane's; X is mirrored */
} AXIS[ANGLES + 2] = {{SIDEWAYS, SIDEWAYS, -0.01}, {VERTICAL, VERTICAL, 0.01}, {BACK, FORWARD, 0.01},
                      {YAW, YAW, 1},               {UP, DOWN, 1}};
static const char *const HEAD[AXES] = {
    "sim/graphics/view/pilots_head_x",   "sim/graphics/view/pilots_head_y",   "sim/graphics/view/pilots_head_z",
    "sim/graphics/view/pilots_head_psi", "sim/graphics/view/pilots_head_the", "sim/graphics/view/pilots_head_phi"};

/* Commands that set the view angles... */
static const char *const SET_VIEW[] = {
    "sim/view/default_view", "sim/view/3d_cockpit_cmnd_look", "sim/view/forward_with_nothing",
    "custom/view/dial_left", "custom/view/dial_center",       "custom/view/dial_right"};
/* The ones that look straight ahead also make the current head pose the neutral one. */
static const char *const FORWARD_VIEW[] = {"sim/view/default_view", "sim/view/forward_with_nothing",
                                           "custom/view/dial_center"};
/* ...and commands that turn the view for as long as they are held. */
static const char *const TURN_VIEW[] = {
    "sim/general/hat_switch_left",    "sim/general/hat_switch_right",    "sim/general/hat_switch_up",
    "sim/general/hat_switch_down",    "sim/general/hat_switch_up_left",  "sim/general/hat_switch_up_right",
    "sim/general/hat_switch_down_left", "sim/general/hat_switch_down_right", "sim/general/rot_left",
    "sim/general/rot_right",          "sim/general/rot_up",              "sim/general/rot_down",
    "sim/general/rot_left_fast",      "sim/general/rot_right_fast",      "sim/general/rot_up_fast",
    "sim/general/rot_down_fast",      "sim/general/rot_left_slow",       "sim/general/rot_right_slow",
    "sim/general/rot_up_slow",        "sim/general/rot_down_slow",       "sim/view/glance_left",
    "sim/view/glance_right"};
#define COUNT(a) (sizeof(a) / sizeof *(a))

static XPLMDataRef head[AXES], view_type, active_ref;
static XPLMCommandRef toggle_cmd, center_cmd;
static XPLMFlightLoopID loop_id;
static XPLMMenuID menu;
static int menu_slot, toggle_item;

static const volatile double *shm;
static float next_try, last_change, blend;
static double seen[AXES], center[AXES], pose[AXES], raw_pose[AXES], last_raw[AXES], speed[AXES];
static int filtering;
static float base[AXES], written[AXES];
static int enabled = 1, applied, stale = 1, tracking, turning, turned, view_set;
static pid_t opener;
static int calibrating = 1; /* waiting for a still head */
static float still_for, last_face = -LOST_S;
static double still[AXES];
static XPLMWindowID notice;
static float done_until;
static float yield_until, rewatch_at = -1, held[AXES];

/* Open opentrack behind X-Plane. If it is already open, nothing changes. It starts tracking on its own, because
 * build.sh adds X-Plane to its list of programs to watch. */
static void open_opentrack(void) {
    if (opener > 0) return;
    /* A clean environment: `open` hands its own to the app, and Steam puts its overlay library in X-Plane's. */
    char home[1024];
    const char *dir = getenv("HOME");
    snprintf(home, sizeof home, "HOME=%s", dir ? dir : "/");
    char *const args[] = {"open", "-g", "-b", OPENTRACK_ID, NULL};
    char *const env[] = {home, "PATH=/usr/bin:/bin", NULL};
    if (posix_spawn(&opener, "/usr/bin/open", NULL, NULL, args, env) != 0) {
        opener = 0;
        XPLMDebugString("X-Plane Head Tracking: could not run /usr/bin/open\n");
    }
}

static void check_opener(void) {
    int status;
    if (opener <= 0 || waitpid(opener, &status, WNOHANG) == 0) return;
    opener = 0;
    if (!WIFEXITED(status) || WEXITSTATUS(status) != 0)
        XPLMDebugString("X-Plane Head Tracking: could not open opentrack; is it installed?\n");
}

/* Smooth curve through the points that never overshoots them (monotone cubic); level at both ends. */
static void prepare_curve(curve_t *c) {
    for (int i = 0; i < c->count; i++) {
        c->slope[i] = 0;
        if (i == 0 || i == c->count - 1) continue;
        double before = (c->y[i] - c->y[i - 1]) / (c->x[i] - c->x[i - 1]);
        double after = (c->y[i + 1] - c->y[i]) / (c->x[i + 1] - c->x[i]);
        if (before * after > 0) c->slope[i] = 2 * before * after / (before + after);
    }
}

static double curve_at(const curve_t *c, double x) {
    if (c->count == 0 || x <= c->x[0]) return 0;
    if (x >= c->x[c->count - 1]) return c->y[c->count - 1];
    int i = 0;
    while (x > c->x[i + 1]) i++;
    double w = c->x[i + 1] - c->x[i], t = (x - c->x[i]) / w, u = 1 - t;
    return u * u * ((1 + 2 * t) * c->y[i] + t * w * c->slope[i]) +
           t * t * ((3 - 2 * t) * c->y[i + 1] - u * w * c->slope[i + 1]);
}

/* A line that makes no sense leaves its movement as it was. */
static void load_curves(void) {
    char path[1024] = "", line[512];
    XPLMGetPluginInfo(XPLMGetMyID(), NULL, path, NULL, NULL);
    for (int i = 0; i < 2; i++) { /* HeadTracking/mac_x64/HeadTracking.xpl */
        char *slash = strrchr(path, '/');
        if (slash) *slash = 0;
    }
    strlcat(path, "/curves.txt", sizeof path);
    FILE *file = fopen(path, "r");
    if (!file) {
        XPLMDebugString("X-Plane Head Tracking: curves.txt not found, so the view will not move\n");
        return;
    }
    while (fgets(line, sizeof line, file)) {
        char *at = line, *word, *end;
        at[strcspn(at, "#\r\n")] = 0;
        if (!(word = strsep(&at, " \t")) || !*word) continue;
        if (!strcmp(word, "smoothing")) {
            double value = at ? strtod(at, NULL) : 0;
            if (value >= 0.2 && value <= 5) smoothing = value;
            continue;
        }
        curve_t next = {0}, *into = NULL;
        for (int i = 0; i < CURVES; i++)
            if (!strcmp(word, curves[i].name)) into = &curves[i];
        int ok = into && at;
        while (ok && at[strspn(at, " \t")]) {
            int n = next.count;
            ok = n < MAX_POINTS;
            if (!ok) break;
            next.x[n] = strtod(at, &end);
            ok = end != at;
            at = end;
            next.y[n] = strtod(at, &end);
            ok = ok && end != at && isfinite(next.x[n]) && isfinite(next.y[n]) && next.x[n] >= 0 &&
                 (n ? next.x[n] > next.x[n - 1] : next.y[n] == 0);
            at = end;
            next.count++;
        }
        if (ok && next.count >= 2) {
            next.name = into->name;
            *into = next;
            prepare_curve(into);
        } else {
            XPLMDebugString("X-Plane Head Tracking: ignored a line in curves.txt: ");
            XPLMDebugString(word);
            XPLMDebugString("\n");
        }
    }
    fclose(file);
}

static double view_offset(int axis) {
    if (axis >= (int)COUNT(AXIS)) return 0;
    double moved = pose[axis] - center[axis];
    const curve_t *c = &curves[moved < 0 ? AXIS[axis].negative : AXIS[axis].positive];
    return copysign(curve_at(c, fabs(moved)), moved) * AXIS[axis].unit;
}

static void open_shm(void) {
    int fd = shm_open(SHM_NAME, O_RDONLY, 0);
    if (fd < 0) return;
    struct stat st;
    if (fstat(fd, &st) == 0 && st.st_size >= (off_t)(AXES * sizeof(double))) {
        void *mem = mmap(NULL, AXES * sizeof(double), PROT_READ, MAP_SHARED, fd, 0);
        if (mem != MAP_FAILED) shm = mem;
    }
    close(fd);
}

static void smooth_pose(double dt) {
    if (!filtering) {
        filtering = 1;
        memcpy(pose, raw_pose, sizeof pose);
        memcpy(last_raw, raw_pose, sizeof last_raw);
        memset(speed, 0, sizeof speed);
        return;
    }
    if (dt <= 0) return;
    for (int i = 0; i < AXES; i++) {
        double now = (raw_pose[i] - last_raw[i]) / dt;
        speed[i] += (1 - exp(-2 * M_PI * SPEED_HZ * dt)) * (now - speed[i]);
        double cutoff = (FILTER[i].still + FILTER[i].speed * fabs(speed[i])) / smoothing;
        pose[i] += (1 - exp(-2 * M_PI * cutoff * dt)) * (raw_pose[i] - pose[i]);
    }
    memcpy(last_raw, raw_pose, sizeof last_raw);
}

static void read_pose(float now, float since_last) {
    if (!shm) {
        if (now < next_try) return;
        next_try = now + RETRY_S;
        open_shm();
        if (!shm) return;
        for (int i = 0; i < AXES; i++) seen[i] = shm[i];
        last_change = now - STALE_S;
    }
    double raw[AXES];
    int changed = 0;
    for (int i = 0; i < AXES; i++) {
        raw[i] = shm[i];
        if (!isfinite(raw[i])) return;
        changed |= raw[i] != seen[i];
    }
    if (changed) {
        memcpy(seen, raw, sizeof seen);
        last_change = now;
    }
    stale = now - last_change >= STALE_S;
    if (!stale)
    {
        for (int i = 0; i < AXES; i++) raw_pose[i] = raw[i] * SCALE[i];
        smooth_pose(since_last);
    }
}

/* Give the position back as the pilot left it. A script that moved the head during the frame keeps its change. */
static void restore_position(void) {
    if (!applied) return;
    applied = 0;
    for (int i = 0; i < ANGLES; i++) XPLMSetDataf(head[i], base[i] + (XPLMGetDataf(head[i]) - written[i]));
}

static void take_center(void) {
    memcpy(center, pose, sizeof center);
    if (calibrating) done_until = XPLMGetElapsedTime() + DONE_S;
    calibrating = 0;
}

/* The notice is drawn with the system font into an image, because X-Plane's own text has one size and no bold. */
enum { LOOKING, DONE, COUNTING }; /* COUNTING + seconds left */
static struct {
    int state, height, uploaded, texture;
    void *pixels;
} image = {.state = -1};

static int speaks_portuguese(void) {
    int found = 0;
    CFArrayRef languages = CFLocaleCopyPreferredLanguages();
    for (CFIndex i = 0; languages && i < CFArrayGetCount(languages); i++)
        found |= CFStringHasPrefix(CFArrayGetValueAtIndex(languages, i), CFSTR("pt"));
    if (languages) CFRelease(languages);
    return found;
}

/* Only the keyboard profiles of the two Cessnas have the H key. */
static int has_key(void) {
    char icao[41] = "";
    XPLMDataRef ref = XPLMFindDataRef("sim/aircraft/view/acf_ICAO");
    if (ref) XPLMGetDatab(ref, icao, 0, sizeof icao - 1);
    return !strcmp(icao, "C152") || !strcmp(icao, "C172");
}

static void add_text(CFMutableAttributedStringRef text, CFStringRef part, CTFontUIFontType type, double size) {
    CTFontRef font = CTFontCreateUIFontForLanguage(type, size, NULL);
    CGFloat white[] = {1, 1, 1, 1};
    CGColorSpaceRef rgb = CGColorSpaceCreateDeviceRGB();
    CGColorRef color = CGColorCreate(rgb, white);
    CFIndex start = CFAttributedStringGetLength(text);
    CFAttributedStringReplaceString(text, CFRangeMake(start, 0), part);
    CFRange range = CFRangeMake(start, CFStringGetLength(part));
    CFAttributedStringSetAttribute(text, range, kCTFontAttributeName, font);
    CFAttributedStringSetAttribute(text, range, kCTForegroundColorAttributeName, color);
    CGColorRelease(color);
    CGColorSpaceRelease(rgb);
    CFRelease(font);
}

static void render_notice(int state) {
    int pt = speaks_portuguese();
    CFMutableAttributedStringRef text = CFAttributedStringCreateMutable(NULL, 0);
    add_text(text, CFSTR("X-Plane Head Tracking " VERSION "\n"), kCTFontUIFontEmphasizedSystem, TITLE_PX);
    if (state == DONE)
        add_text(text, pt ? CFSTR("Pronto, a vista está centralizada.\nAperte W para centralizar de novo.\n")
                          : CFSTR("Done, the view is centered.\nPress W to center it again.\n"),
                 kCTFontUIFontSystem, TEXT_PX);
    else {
        add_text(text, pt ? CFSTR("Olhe para a frente e fique parado.\n") : CFSTR("Look straight ahead and hold still.\n"),
                 kCTFontUIFontSystem, TEXT_PX);
        CFStringRef line = state == LOOKING
                               ? CFStringCreateCopy(NULL, pt ? CFSTR("Procurando seu rosto...\n")
                                                             : CFSTR("Looking for your face...\n"))
                               : CFStringCreateWithFormat(NULL, NULL, pt ? CFSTR("Centralizando em %d...\n")
                                                                         : CFSTR("Centering in %d...\n"),
                                                          state - COUNTING);
        add_text(text, line, kCTFontUIFontSystem, TEXT_PX);
        CFRelease(line);
    }
    add_text(text, pt ? CFSTR("Dica: ") : CFSTR("Tip: "), kCTFontUIFontEmphasizedSystem, TEXT_PX);
    if (has_key())
        add_text(text, pt ? CFSTR("A tecla H para o movimento da vista, mas a câmera continua ligada até você fechar o "
                                  "X-Plane ou o OpenTrack.")
                          : CFSTR("The H key stops the view, but the camera stays on until you close X-Plane or "
                                  "OpenTrack."),
                 kCTFontUIFontSystem, TEXT_PX);
    else
        add_text(text, pt ? CFSTR("O menu Plugins para o movimento da vista, mas a câmera continua ligada até você "
                                  "fechar o X-Plane ou o OpenTrack.")
                          : CFSTR("The Plugins menu stops the view, but the camera stays on until you close X-Plane or "
                                  "OpenTrack."),
                 kCTFontUIFontSystem, TEXT_PX);

    CTTextAlignment align = kCTTextAlignmentCenter;
    CGFloat space = 6;
    CTParagraphStyleSetting settings[] = {{kCTParagraphStyleSpecifierAlignment, sizeof align, &align},
                                          {kCTParagraphStyleSpecifierParagraphSpacing, sizeof space, &space}};
    CTParagraphStyleRef style = CTParagraphStyleCreate(settings, 2);
    CFAttributedStringSetAttribute(text, CFRangeMake(0, CFAttributedStringGetLength(text)),
                                   kCTParagraphStyleAttributeName, style);

    CTFramesetterRef setter = CTFramesetterCreateWithAttributedString(text);
    CGSize room = {NOTICE_W - 2 * NOTICE_PAD, 1000};
    CGSize size = CTFramesetterSuggestFrameSizeWithConstraints(setter, CFRangeMake(0, 0), NULL, room, NULL);
    int height = (int)ceil(size.height) + 2 * NOTICE_PAD, w = NOTICE_W * NOTICE_SHARP, h = height * NOTICE_SHARP;
    void *pixels = calloc((size_t)w * h, 4);
    CGColorSpaceRef rgb = CGColorSpaceCreateDeviceRGB();
    CGContextRef draw = pixels ? CGBitmapContextCreate(pixels, w, h, 8, (size_t)w * 4, rgb,
                                                       (CGBitmapInfo)kCGImageAlphaPremultipliedLast)
                               : NULL;
    if (draw) {
        CGContextScaleCTM(draw, NOTICE_SHARP, NOTICE_SHARP);
        CGPathRef box = CGPathCreateWithRoundedRect(CGRectMake(0, 0, NOTICE_W, height), 10, 10, NULL);
        CGContextSetRGBFillColor(draw, 0.05, 0.07, 0.1, 0.8);
        CGContextAddPath(draw, box);
        CGContextFillPath(draw);
        CGPathRef area = CGPathCreateWithRect(CGRectMake(NOTICE_PAD, NOTICE_PAD, room.width, height - 2 * NOTICE_PAD),
                                              NULL);
        CTFrameRef frame = CTFramesetterCreateFrame(setter, CFRangeMake(0, 0), area, NULL);
        CTFrameDraw(frame, draw);
        CFRelease(frame);
        CGPathRelease(area);
        CGPathRelease(box);
        CGContextRelease(draw);
        free(image.pixels);
        image.pixels = pixels;
        image.height = height;
        image.uploaded = 0;
    } else {
        free(pixels);
    }
    image.state = state;
    CGColorSpaceRelease(rgb);
    CFRelease(setter);
    CFRelease(style);
    CFRelease(text);
}

static void draw_notice(XPLMWindowID window, void *ref) {
    (void)ref;
    if (!image.pixels) return;
    int left, top, right, bottom;
    XPLMGetWindowGeometry(window, &left, &top, &right, &bottom);
    XPLMSetGraphicsState(0, 1, 0, 0, 1, 0, 0);
    if (!image.texture) XPLMGenerateTextureNumbers(&image.texture, 1);
    XPLMBindTexture2d(image.texture, 0);
    if (!image.uploaded) {
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, NOTICE_W * NOTICE_SHARP, image.height * NOTICE_SHARP, 0, GL_RGBA,
                     GL_UNSIGNED_BYTE, image.pixels);
        image.uploaded = 1;
    }
    glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); /* the image has its transparency multiplied in */
    glColor4f(1, 1, 1, 1);
    glBegin(GL_QUADS);
    glTexCoord2f(0, 0), glVertex2i(left, top);
    glTexCoord2f(1, 0), glVertex2i(right, top);
    glTexCoord2f(1, 1), glVertex2i(right, top - image.height);
    glTexCoord2f(0, 1), glVertex2i(left, top - image.height);
    glEnd();
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
}

static int pass_click(XPLMWindowID w, int x, int y, XPLMMouseStatus status, void *ref) {
    (void)w, (void)x, (void)y, (void)status, (void)ref;
    return 0;
}
static int pass_wheel(XPLMWindowID w, int x, int y, int wheel, int clicks, void *ref) {
    (void)w, (void)x, (void)y, (void)wheel, (void)clicks, (void)ref;
    return 0;
}
static XPLMCursorStatus pass_cursor(XPLMWindowID w, int x, int y, void *ref) {
    (void)w, (void)x, (void)y, (void)ref;
    return xplm_CursorDefault;
}
static void no_key(XPLMWindowID w, char key, XPLMKeyFlags flags, char vkey, void *ref, int losing) {
    (void)w, (void)key, (void)flags, (void)vkey, (void)ref, (void)losing;
}

static void first_monitor(int index, int left, int top, int right, int bottom, void *ref) {
    int *box = ref;
    if (index == 0) box[0] = left, box[1] = top, box[2] = right, box[3] = bottom;
}

static void create_notice(void) {
    XPLMCreateWindow_t w = {.structSize = sizeof w,
                            .drawWindowFunc = draw_notice,
                            .handleMouseClickFunc = pass_click,
                            .handleKeyFunc = no_key,
                            .handleCursorFunc = pass_cursor,
                            .handleMouseWheelFunc = pass_wheel,
                            .handleRightClickFunc = pass_click,
                            .decorateAsFloatingWindow = xplm_WindowDecorationNone,
                            .layer = xplm_WindowLayerFlightOverlay};
    w.right = NOTICE_W, w.top = 100;
    notice = XPLMCreateWindowEx(&w);
}

static void show_notice(int on) {
    if (!notice || XPLMGetWindowIsVisible(notice) == on) return;
    if (on) {
        int box[4];
        XPLMGetScreenBoundsGlobal(&box[0], &box[1], &box[2], &box[3]);
        XPLMGetAllMonitorBoundsGlobal(first_monitor, box); /* only monitors in full screen */
        int left = (box[0] + box[2] - NOTICE_W) / 2, top = box[1] - (box[1] - box[3]) / 5;
        XPLMSetWindowGeometry(notice, left, top, left + NOTICE_W, top - image.height);
    }
    XPLMSetWindowIsVisible(notice, on);
}

/* Center once the head has been still for a moment. */
static void calibrate(float now, float since_last, int cockpit) {
    if (!stale) last_face = now;
    int ready = enabled && calibrating && cockpit && rewatch_at < 0;
    int moved = !ready || stale;
    for (int i = 0; i < AXES && !moved; i++) moved = fabs(pose[i] - still[i]) > (i < ANGLES ? STILL_CM : STILL_DEG);
    if (moved) {
        memcpy(still, pose, sizeof still);
        still_for = 0;
    } else {
        still_for += since_last < 0.1f ? since_last : 0.1f; /* a frame that hangs says nothing about the head */
        if (still_for >= STILL_S) take_center();
    }
    int asking = ready && calibrating && now - last_face < LOST_S;
    int done = enabled && !calibrating && cockpit && now < done_until;
    if (asking || done) {
        float left_s = STILL_S - still_for;
        int state = done ? DONE : stale ? LOOKING : COUNTING + (left_s > 1 ? (int)ceilf(left_s) : 1);
        if (state != image.state) render_notice(state);
    }
    show_notice(asking || done);
}

static void stop_tracking(void) {
    restore_position();
    if (tracking && !turned)
        for (int i = ANGLES; i < AXES; i++) XPLMSetDataf(head[i], base[i]);
    tracking = 0;
}

static void watch_all(int on);

static float flight_loop(float since_last, float since_loop, int counter, void *ref) {
    (void)since_loop, (void)counter, (void)ref;
    float now = XPLMGetElapsedTime(), offset[AXES];
    restore_position(); /* only if the last frame drew no window phase */
    read_pose(now, since_last);
    check_opener();
    if (rewatch_at >= 0 && now >= rewatch_at) {
        rewatch_at = -1;
        watch_all(0);
        watch_all(1);
        turning = 0;
    }

    int cockpit = XPLMGetDatai(view_type) == VIEW_3D_COCKPIT;
    calibrate(now, since_last, cockpit);

    float step = since_last / BLEND_S;
    blend += enabled && !stale && !calibrating ? step : -step;
    blend = blend < 0 ? 0 : blend > 1 ? 1 : blend;
    if (blend == 0 || !cockpit) {
        stop_tracking();
        return -1.0f;
    }
    float weight = blend * blend * (3 - 2 * blend);
    for (int i = 0; i < AXES; i++) offset[i] = weight * (float)view_offset(i);

    if (!tracking) {
        tracking = 1;
        turned = view_set = 0;
        for (int i = ANGLES; i < AXES; i++) base[i] = XPLMGetDataf(head[i]);
        memset(held, 0, sizeof held);
    }

    for (int i = 0; i < ANGLES; i++) {
        base[i] = XPLMGetDataf(head[i]);
        XPLMSetDataf(head[i], base[i] + offset[i]);
        written[i] = XPLMGetDataf(head[i]); /* X-Plane limits how far the head can go */
    }
    applied = 1;

    int mouse = CGEventSourceButtonState(kCGEventSourceStateCombinedSessionState, kCGMouseButtonRight);
    if (turning > 0 || mouse) yield_until = now + YIELD_S;
    if (now < yield_until) {
        turned = 1; /* the angles belong to the pilot; the offset in them is still the last one written */
        return -1.0f;
    }
    if (turned) {
        for (int i = ANGLES; i < AXES; i++) base[i] = XPLMGetDataf(head[i]) - (view_set ? 0 : held[i]);
        turned = view_set = 0;
    }
    for (int i = ANGLES; i < AXES; i++) {
        XPLMSetDataf(head[i], base[i] + offset[i]);
        held[i] = offset[i];
    }
    return -1.0f;
}

static int window_phase(XPLMDrawingPhase phase, int before, void *ref) {
    (void)phase, (void)before, (void)ref;
    restore_position();
    return 1;
}

static int on_set_view(XPLMCommandRef cmd, XPLMCommandPhase phase, void *ref) {
    (void)cmd, (void)ref;
    if (phase == xplm_CommandBegin) {
        view_set = 1;
        yield_until = XPLMGetElapsedTime() + YIELD_S;
    }
    return 1;
}

static int on_forward_view(XPLMCommandRef cmd, XPLMCommandPhase phase, void *ref) {
    (void)cmd, (void)ref;
    if (phase == xplm_CommandBegin && !stale) take_center();
    return 1;
}

static int on_turn_view(XPLMCommandRef cmd, XPLMCommandPhase phase, void *ref) {
    (void)cmd, (void)ref;
    if (phase == xplm_CommandBegin) turning++;
    if (phase == xplm_CommandEnd && turning > 0) turning--;
    return 1;
}

static void watch(const char *const *names, size_t count, XPLMCommandCallback_f handler, int on) {
    for (size_t i = 0; i < count; i++) {
        /* Creating a command that exists returns it, so a script can add its handler later. */
        XPLMCommandRef cmd = strncmp(names[i], "custom/", 7) ? XPLMFindCommand(names[i])
                                                             : XPLMCreateCommand(names[i], names[i]);
        if (!cmd) continue;
        if (on) XPLMRegisterCommandHandler(cmd, handler, 1, NULL);
        else XPLMUnregisterCommandHandler(cmd, handler, 1, NULL);
    }
}

static void watch_all(int on) {
    watch(SET_VIEW, COUNT(SET_VIEW), on_set_view, on);
    watch(FORWARD_VIEW, COUNT(FORWARD_VIEW), on_forward_view, on);
    watch(TURN_VIEW, COUNT(TURN_VIEW), on_turn_view, on);
}

static void show_state(void) {
    XPLMCheckMenuItem(menu, toggle_item, enabled ? xplm_Menu_Checked : xplm_Menu_Unchecked);
}

static int on_toggle(XPLMCommandRef cmd, XPLMCommandPhase phase, void *ref) {
    (void)cmd, (void)ref;
    if (phase == xplm_CommandBegin) {
        enabled = !enabled;
        show_state();
        if (enabled) {
            calibrating = 1;
            load_curves();
            open_opentrack();
        }
    }
    return 0;
}

static int on_center(XPLMCommandRef cmd, XPLMCommandPhase phase, void *ref) {
    (void)cmd, (void)ref;
    if (phase == xplm_CommandBegin && !stale) take_center();
    return 0;
}

static int get_active(void *ref) {
    (void)ref;
    return enabled && !stale && !calibrating;
}

PLUGIN_API int XPluginStart(char *name, char *sig, char *desc) {
    strcpy(name, "X-Plane Head Tracking");
    strcpy(sig, "custom.head_tracking");
    strcpy(desc, "Moves the pilot's head with opentrack, on top of the current view.");
    XPLMEnableFeature("XPLM_USE_NATIVE_PATHS", 1);

    for (int i = 0; i < AXES; i++)
        if (!(head[i] = XPLMFindDataRef(HEAD[i]))) return 0;
    view_type = XPLMFindDataRef("sim/graphics/view/view_type");

    toggle_cmd = XPLMCreateCommand("custom/head_tracking/toggle", "Head tracking: on or off");
    center_cmd = XPLMCreateCommand("custom/head_tracking/center", "Head tracking: center on the current pose");
    XPLMRegisterCommandHandler(toggle_cmd, on_toggle, 1, NULL);
    XPLMRegisterCommandHandler(center_cmd, on_center, 1, NULL);
    active_ref = XPLMRegisterDataAccessor("custom/head_tracking/active", xplmType_Int, 0, get_active, NULL, NULL, NULL,
                                          NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL);

    menu_slot = XPLMAppendMenuItem(XPLMFindPluginsMenu(), "X-Plane Head Tracking", NULL, 0);
    menu = XPLMCreateMenu("X-Plane Head Tracking", XPLMFindPluginsMenu(), menu_slot, NULL, NULL);
    toggle_item = XPLMAppendMenuItemWithCommand(menu, "Enabled", toggle_cmd);
    XPLMAppendMenuItemWithCommand(menu, "Center", center_cmd);
    show_state();
    return 1;
}

PLUGIN_API int XPluginEnable(void) {
    XPLMCreateFlightLoop_t loop = {sizeof loop, xplm_FlightLoop_Phase_AfterFlightModel, flight_loop, NULL};
    loop_id = XPLMCreateFlightLoop(&loop);
    XPLMScheduleFlightLoop(loop_id, -1.0f, 1);
    XPLMRegisterDrawCallback(window_phase, xplm_Phase_Window, 1, NULL);
    watch_all(1);
    create_notice();
    load_curves();
    if (enabled) open_opentrack();
    return 1;
}

PLUGIN_API void XPluginDisable(void) {
    stop_tracking();
    watch_all(0);
    turning = 0;
    XPLMUnregisterDrawCallback(window_phase, xplm_Phase_Window, 1, NULL);
    XPLMDestroyFlightLoop(loop_id);
    if (notice) XPLMDestroyWindow(notice);
    notice = NULL;
    if (image.texture) glDeleteTextures(1, (GLuint *)&image.texture);
    free(image.pixels);
    memset(&image, 0, sizeof image);
    image.state = -1;
    blend = 0;
}

PLUGIN_API void XPluginStop(void) {
    XPLMUnregisterCommandHandler(toggle_cmd, on_toggle, 1, NULL);
    XPLMUnregisterCommandHandler(center_cmd, on_center, 1, NULL);
    XPLMUnregisterDataAccessor(active_ref);
    XPLMDestroyMenu(menu);
    if (shm) munmap((void *)shm, AXES * sizeof(double));
}

PLUGIN_API void XPluginReceiveMessage(XPLMPluginID from, int msg, void *param) {
    (void)from;
    /* An aircraft script that owns a command ends its handling, so handlers registered earlier never run. Go
     * to the front of the queue again once the scripts of a new aircraft are in place. */
    if ((msg == XPLM_MSG_PLANE_LOADED && !param) || msg == XPLM_MSG_AIRPORT_LOADED)
        rewatch_at = XPLMGetElapsedTime() + REWATCH_S;
}
