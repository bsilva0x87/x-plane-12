/*
 * Reset Flight: an X-Plane 12 plugin that restarts an approach without reloading the flight.
 *
 * It adds "Reset Flight" to the Plugins menu, tied to the command custom/flight/quick_reset.
 *
 * sim/operation/reset_flight reloads weather, airports and aircraft, which freezes the screen for
 * several seconds. When the flight started in the air (for example on a 3 NM final), this command
 * moves the aircraft back to its saved starting position, attitude and speed instead, over the
 * scenery that is already loaded. Elevator trim and flaps return to their starting values and the
 * autopilot disconnects. Fuel, radios, engine controls, weather and time stay as they are.
 *
 * The native reset is used when a move is not enough: the flight started on the ground, the
 * aircraft crashed, no engine is running, or a replay is on. Presses that arrive while a reset is
 * loading, or right after one, are ignored.
 */
#include <stddef.h>
#include <string.h>

/* The part of the X-Plane SDK (XPLM) used here. */
typedef void *XPLMDataRef;
typedef void *XPLMCommandRef;
typedef void *XPLMMenuID;
typedef int XPLMPluginID;
typedef int (*XPLMCommandCallback_f)(XPLMCommandRef, int phase, void *refcon);
typedef float (*XPLMFlightLoop_f)(float, float, int, void *refcon);

extern XPLMDataRef XPLMFindDataRef(const char *);
extern int XPLMGetDatai(XPLMDataRef);
extern float XPLMGetDataf(XPLMDataRef);
extern void XPLMSetDataf(XPLMDataRef, float);
extern double XPLMGetDatad(XPLMDataRef);
extern void XPLMSetDatad(XPLMDataRef, double);
extern int XPLMGetDatavi(XPLMDataRef, int *, int offset, int max);
extern int XPLMGetDatavf(XPLMDataRef, float *, int offset, int max);
extern void XPLMSetDatavf(XPLMDataRef, float *, int offset, int count);
extern void XPLMLocalToWorld(double, double, double, double *, double *, double *);
extern void XPLMWorldToLocal(double, double, double, double *, double *, double *);
extern XPLMCommandRef XPLMFindCommand(const char *);
extern XPLMCommandRef XPLMCreateCommand(const char *, const char *);
extern void XPLMCommandOnce(XPLMCommandRef);
extern void XPLMRegisterCommandHandler(XPLMCommandRef, XPLMCommandCallback_f, int before, void *);
extern void XPLMUnregisterCommandHandler(XPLMCommandRef, XPLMCommandCallback_f, int before, void *);
extern XPLMMenuID XPLMFindPluginsMenu(void);
extern int XPLMAppendMenuItemWithCommand(XPLMMenuID, const char *, XPLMCommandRef);
extern void XPLMRegisterFlightLoopCallback(XPLMFlightLoop_f, float interval, void *);
extern void XPLMUnregisterFlightLoopCallback(XPLMFlightLoop_f, void *);
extern float XPLMGetElapsedTime(void);
extern void XPLMDebugString(const char *);

enum { COMMAND_BEGIN = 0, MSG_AIRPORT_LOADED = 103, MAX_ENGINES = 16 };

#define EXPORT __attribute__((visibility("default")))

static const float MIN_START_AGL_M = 100.0f; /* below this, the flight started on the ground */
static const float COOLDOWN_S = 3.0f;        /* ignore presses this long after a reset */
static const float RELOAD_LIMIT_S = 60.0f;   /* stop waiting for a native reset after this long */
static const int SETTLE_FRAMES = 5;          /* frames to wait before saving the start */

static struct {
	XPLMDataRef x, y, z, vx, vy, vz, q, p_rate, q_rate, r_rate, agl;
	XPLMDataRef trim, flaps, servos, crashed, replay, engines, flight_time;
} dr;

static struct {
	int valid;
	double lat, lon, alt;
	float vx, vy, vz, q[4], agl, trim, flaps;
} start;

static XPLMCommandRef cmd_quick, cmd_native, cmd_servos_off;
static int settle_frames;
static int reloading;
static float reload_time;
static float ready_time; /* presses before this moment are ignored */
static float last_flight_time;

static void save_start(void)
{
	XPLMLocalToWorld(XPLMGetDatad(dr.x), XPLMGetDatad(dr.y), XPLMGetDatad(dr.z),
	                 &start.lat, &start.lon, &start.alt);
	start.vx = XPLMGetDataf(dr.vx);
	start.vy = XPLMGetDataf(dr.vy);
	start.vz = XPLMGetDataf(dr.vz);
	XPLMGetDatavf(dr.q, start.q, 0, 4);
	start.agl = XPLMGetDataf(dr.agl);
	start.trim = XPLMGetDataf(dr.trim);
	start.flaps = XPLMGetDataf(dr.flaps);
	start.valid = 1;
}

static int engine_running(void)
{
	int running[MAX_ENGINES] = {0};
	int n = XPLMGetDatavi(dr.engines, running, 0, MAX_ENGINES);
	for (int i = 0; i < n; i++)
		if (running[i])
			return 1;
	return 0;
}

static int can_move(void)
{
	return start.valid && start.agl > MIN_START_AGL_M && !XPLMGetDatai(dr.crashed) &&
	       !XPLMGetDatai(dr.replay) && engine_running();
}

static void move_to_start(void)
{
	double x, y, z;

	if (XPLMGetDatai(dr.servos))
		XPLMCommandOnce(cmd_servos_off);
	XPLMWorldToLocal(start.lat, start.lon, start.alt, &x, &y, &z);
	XPLMSetDatad(dr.x, x);
	XPLMSetDatad(dr.y, y);
	XPLMSetDatad(dr.z, z);
	XPLMSetDatavf(dr.q, start.q, 0, 4);
	XPLMSetDataf(dr.vx, start.vx);
	XPLMSetDataf(dr.vy, start.vy);
	XPLMSetDataf(dr.vz, start.vz);
	XPLMSetDataf(dr.p_rate, 0.0f);
	XPLMSetDataf(dr.q_rate, 0.0f);
	XPLMSetDataf(dr.r_rate, 0.0f);
	XPLMSetDataf(dr.trim, start.trim);
	XPLMSetDataf(dr.flaps, start.flaps);
}

static int quick_reset(XPLMCommandRef cmd, int phase, void *refcon)
{
	float now = XPLMGetElapsedTime();

	(void)cmd;
	(void)refcon;
	if (phase != COMMAND_BEGIN)
		return 0;
	if (reloading && now - reload_time < RELOAD_LIMIT_S)
		return 0;
	if (now < ready_time || settle_frames > 0)
		return 0;

	if (can_move()) {
		XPLMDebugString("Reset Flight: moved back to the start of the flight\n");
		move_to_start();
		ready_time = now + COOLDOWN_S;
	} else {
		XPLMDebugString("Reset Flight: using the native reset\n");
		reloading = 1;
		reload_time = now;
		XPLMCommandOnce(cmd_native);
	}
	return 0;
}

static void flight_started(void)
{
	start.valid = 0;
	settle_frames = SETTLE_FRAMES;
}

static float flight_loop(float since_call, float since_loop, int counter, void *refcon)
{
	float flight_time = XPLMGetDataf(dr.flight_time);

	(void)since_call;
	(void)since_loop;
	(void)counter;
	(void)refcon;
	if (flight_time < last_flight_time)
		flight_started();
	last_flight_time = flight_time;

	if (settle_frames > 0 && --settle_frames == 0) {
		save_start();
		if (reloading) {
			reloading = 0;
			ready_time = XPLMGetElapsedTime() + COOLDOWN_S;
		}
	}
	return -1.0f; /* every frame */
}

EXPORT int XPluginStart(char *name, char *sig, char *desc)
{
	strcpy(name, "Reset Flight");
	strcpy(sig, "custom.flight.quick_reset");
	strcpy(desc, "Restarts the flight from its starting point without reloading it.");

	dr.x = XPLMFindDataRef("sim/flightmodel/position/local_x");
	dr.y = XPLMFindDataRef("sim/flightmodel/position/local_y");
	dr.z = XPLMFindDataRef("sim/flightmodel/position/local_z");
	dr.vx = XPLMFindDataRef("sim/flightmodel/position/local_vx");
	dr.vy = XPLMFindDataRef("sim/flightmodel/position/local_vy");
	dr.vz = XPLMFindDataRef("sim/flightmodel/position/local_vz");
	dr.q = XPLMFindDataRef("sim/flightmodel/position/q");
	dr.p_rate = XPLMFindDataRef("sim/flightmodel/position/P");
	dr.q_rate = XPLMFindDataRef("sim/flightmodel/position/Q");
	dr.r_rate = XPLMFindDataRef("sim/flightmodel/position/R");
	dr.agl = XPLMFindDataRef("sim/flightmodel/position/y_agl");
	dr.trim = XPLMFindDataRef("sim/cockpit2/controls/elevator_trim");
	dr.flaps = XPLMFindDataRef("sim/cockpit2/controls/flap_handle_request_ratio");
	dr.servos = XPLMFindDataRef("sim/cockpit2/autopilot/servos_on");
	dr.crashed = XPLMFindDataRef("sim/flightmodel2/misc/has_crashed");
	dr.replay = XPLMFindDataRef("sim/time/is_in_replay");
	dr.engines = XPLMFindDataRef("sim/flightmodel/engine/ENGN_running");
	dr.flight_time = XPLMFindDataRef("sim/time/total_flight_time_sec");

	cmd_native = XPLMFindCommand("sim/operation/reset_flight");
	cmd_servos_off = XPLMFindCommand("sim/autopilot/servos_off_any");
	cmd_quick = XPLMCreateCommand("custom/flight/quick_reset", "Reset Flight, without reloading");

	XPLMDataRef *refs = (XPLMDataRef *)&dr;
	for (size_t i = 0; i < sizeof dr / sizeof *refs; i++)
		if (!refs[i]) {
			XPLMDebugString("Reset Flight: a dataref is missing, plugin not started\n");
			return 0;
		}
	if (!cmd_native || !cmd_servos_off || !cmd_quick) {
		XPLMDebugString("Reset Flight: a command is missing, plugin not started\n");
		return 0;
	}
	XPLMAppendMenuItemWithCommand(XPLMFindPluginsMenu(), "Reset Flight", cmd_quick);
	return 1;
}

EXPORT void XPluginStop(void) {}

EXPORT int XPluginEnable(void)
{
	XPLMRegisterCommandHandler(cmd_quick, quick_reset, 1, NULL);
	XPLMRegisterFlightLoopCallback(flight_loop, -1.0f, NULL);
	return 1;
}

EXPORT void XPluginDisable(void)
{
	XPLMUnregisterFlightLoopCallback(flight_loop, NULL);
	XPLMUnregisterCommandHandler(cmd_quick, quick_reset, 1, NULL);
}

EXPORT void XPluginReceiveMessage(XPLMPluginID from, int message, void *param)
{
	(void)from;
	(void)param;
	if (message == MSG_AIRPORT_LOADED)
		flight_started();
}
