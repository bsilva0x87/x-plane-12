//go:build ignore

// Render an aircraft checklist JSON into a black & white monospace PDF.
//
// Usage:
//
//		go run scripts/build_checklist.go <aircraft.json> [--out-dir DIR] [--html-only] [--preview DIR]
//
//	  - Reads the checklist data (schema: references/data-schema.md).
//	  - Builds an HTML page styled by assets/checklist.css (A5 portrait, SF Mono / Menlo).
//	  - Prints it to PDF with headless Google Chrome or Chromium (standard library only).
//	  - Default output: the repo's outputs/checklists, else AviTab's charts folder, else ~/Documents.
//	  - --preview DIR also writes PNG pages through pdftoppm (if installed) for visual review.
package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"html"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

type obj = map[string]any

var (
	skillDir  string
	assetsDir string
	repoDir   string
)

func init() {
	_, file, _, _ := runtime.Caller(0) // .../skills/aircraft-checklist/scripts/build_checklist.go
	file, _ = filepath.EvalSymlinks(file)
	skillDir = filepath.Dir(filepath.Dir(file))
	assetsDir = filepath.Join(skillDir, "assets")
	repoDir = filepath.Dir(filepath.Dir(skillDir))
}

func e(v any) string { return html.EscapeString(fmt.Sprint(v)) }

func str(m obj, k string) string {
	if v, ok := m[k]; ok && v != nil {
		return fmt.Sprint(v)
	}
	return ""
}

func has(m obj, k string) bool { _, ok := m[k]; return ok }

func truthy(m obj, k string) bool {
	v, ok := m[k]
	if !ok || v == nil {
		return false
	}
	switch t := v.(type) {
	case bool:
		return t
	case string:
		return t != ""
	}
	return true
}

func fileURI(p string) string { return (&url.URL{Scheme: "file", Path: p}).String() }

func exists(p string) bool { _, err := os.Stat(p); return err == nil }

func fontFaces() string {
	home, _ := os.UserHomeDir()
	dirs := []string{filepath.Join(home, "Library/Fonts"), "/Library/Fonts",
		"/System/Applications/Utilities/Terminal.app/Contents/Resources/Fonts"}
	faces := []struct {
		w     int
		style string
		file  string
	}{
		{400, "normal", "SFMono-Regular.otf"}, {400, "italic", "SFMono-RegularItalic.otf"},
		{500, "normal", "SFMono-Medium.otf"}, {500, "italic", "SFMono-MediumItalic.otf"},
		{700, "normal", "SFMono-Bold.otf"}, {700, "italic", "SFMono-BoldItalic.otf"},
		{800, "normal", "SFMono-Heavy.otf"}, {800, "italic", "SFMono-HeavyItalic.otf"},
	}
	var rules []string
	for _, f := range faces {
		for _, d := range dirs {
			p := filepath.Join(d, f.file)
			if exists(p) {
				rules = append(rules, fmt.Sprintf("@font-face{font-family:'CL Mono';font-weight:%d;font-style:%s;src:url('%s');}",
					f.w, f.style, fileURI(p)))
				break
			}
		}
	}
	return strings.Join(rules, "\n")
}

// findLogo: the logo lives in the repo at resources/branding/; skill assets/ is a fallback.
func findLogo(name string) string {
	for _, p := range []string{filepath.Join(repoDir, "resources", "branding", name), filepath.Join(assetsDir, name)} {
		if exists(p) {
			return p
		}
	}
	return filepath.Join(assetsDir, name)
}

func defaultOutDir() string {
	if d := os.Getenv("CHECKLIST_OUT_DIR"); d != "" {
		if strings.HasPrefix(d, "~/") {
			home, _ := os.UserHomeDir()
			d = filepath.Join(home, d[2:])
		}
		return d
	}
	if d := filepath.Join(repoDir, "outputs", "checklists"); exists(d) {
		return d
	}
	home, _ := os.UserHomeDir()
	xp := os.Getenv("XPLANE_ROOT")
	if xp == "" {
		xp = filepath.Join(home, "Library/Application Support/Steam/steamapps/common/X-Plane 12")
	}
	if av := filepath.Join(xp, "Resources/plugins/AviTab"); exists(av) {
		return filepath.Join(av, "charts")
	}
	return filepath.Join(home, "Documents/X-Plane Checklists")
}

func renderItem(it obj, n int) string {
	switch {
	case has(it, "note"):
		return fmt.Sprintf(`<div class="note"><span class="tag">NOTA</span> %s</div>`, e(it["note"]))
	case has(it, "xp") && !has(it, "c"):
		return fmt.Sprintf(`<div class="note xp"><span class="tag">XP12</span> %s</div>`, e(it["xp"]))
	case has(it, "sub"):
		return fmt.Sprintf(`<div class="sub">%s</div>`, e(it["sub"]))
	case has(it, "warn"):
		return fmt.Sprintf(`<div class="warn">%s</div>`, e(it["warn"]))
	}
	cls := "item"
	if truthy(it, "memory") {
		cls = "item mem"
	}
	row := fmt.Sprintf(`<div class="%s"><span class="n">%d</span><span class="c">%s</span><span class="dots"></span><span class="r">%s</span></div>`,
		cls, n, e(str(it, "c")), e(str(it, "r")))
	if truthy(it, "xp") {
		row += fmt.Sprintf(`<div class="note xp indent"><span class="tag">XP12</span> %s</div>`, e(it["xp"]))
	}
	if truthy(it, "hw") {
		row += fmt.Sprintf(`<div class="note hw indent"><span class="tag">YOKE</span> %s</div>`, e(it["hw"]))
	}
	return row
}

func brk(m obj) string {
	if truthy(m, "page_break") {
		return " brk"
	}
	return ""
}

func renderSection(sec obj) string {
	kind := str(sec, "kind")
	if kind == "" {
		kind = "normal"
	}
	h2 := fmt.Sprintf(`<h2><span class="num">%s</span>%s`, e(str(sec, "num")), e(str(sec, "title")))
	if truthy(sec, "phase") {
		h2 += fmt.Sprintf(`<span class="phase">%s</span>`, e(sec["phase"]))
	}
	out := []string{fmt.Sprintf(`<section class="sec %s%s">`, kind, brk(sec)), h2 + "</h2>"}
	n := 0
	items, _ := sec["items"].([]any)
	for _, raw := range items {
		it, _ := raw.(obj)
		if has(it, "c") {
			n++
		}
		out = append(out, renderItem(it, n))
	}
	if truthy(sec, "end") {
		out = append(out, fmt.Sprintf(`<div class="end">— %s —</div>`, e(sec["end"])))
	}
	out = append(out, "</section>")
	return strings.Join(out, "\n")
}

func renderTable(t obj) string {
	var rows, head, notes strings.Builder
	rs, _ := t["rows"].([]any)
	for _, r := range rs {
		rows.WriteString("<tr>")
		cells, _ := r.([]any)
		for _, c := range cells {
			rows.WriteString("<td>" + e(c) + "</td>")
		}
		rows.WriteString("</tr>")
	}
	hs, _ := t["header"].([]any)
	for _, h := range hs {
		head.WriteString("<th>" + e(h) + "</th>")
	}
	ns, _ := t["notes"].([]any)
	for _, n := range ns {
		notes.WriteString(`<div class="note"><span class="tag">NOTA</span> ` + e(n) + "</div>")
	}
	return fmt.Sprintf(`<section class="sec table%s"><h2><span class="num">%s</span>%s</h2><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>%s</section>`,
		brk(t), e(str(t, "num")), e(str(t, "title")), head.String(), rows.String(), notes.String())
}

func buildHTML(d obj) (string, error) {
	cssBytes, err := os.ReadFile(filepath.Join(assetsDir, "checklist.css"))
	if err != nil {
		return "", err
	}
	logoName := str(d, "logo")
	if logoName == "" {
		logoName = "logo-aeroclube-pr.png"
	}
	footerLeft := fmt.Sprintf("%s · %s · %s", str(d, "organization"), str(d, "short"), str(d, "revision"))
	css := strings.ReplaceAll(string(cssBytes), "__FOOTER_LEFT__", strings.ReplaceAll(footerLeft, `"`, "'"))

	blocks, _ := d["blocks"].([]any)
	var toc strings.Builder
	for _, raw := range blocks {
		b, _ := raw.(obj)
		if v, ok := b["toc"]; ok && v == false {
			continue
		}
		toc.WriteString(fmt.Sprintf(`<li><span class="num">%s</span>%s</li>`, e(str(b, "num")), e(str(b, "title"))))
	}
	org := ""
	if !truthy(d, "logo_has_name") {
		org = fmt.Sprintf(`<div class="org">%s</div>`, e(str(d, "organization")))
	}
	var sources []string
	if ss, ok := d["sources"].([]any); ok {
		for _, s := range ss {
			sources = append(sources, e(s))
		}
	}
	cover := fmt.Sprintf(`
<header class="cover">
  <img class="logo" src="%s" alt="">
  %s
  <div class="rule"></div>
  <h1>%s</h1>
  <div class="subtitle">%s</div>
  <div class="meta">
    <div><b>SIMULADOR</b> %s</div>
    <div><b>VARIANTE</b> %s</div>
    <div><b>REVISÃO</b> %s</div>
  </div>
  <ol class="toc">%s</ol>
  <div class="disclaimer">%s</div>
  <div class="sources"><b>FONTES</b> %s</div>
</header>`, fileURI(findLogo(logoName)), org, e(str(d, "title")), e(str(d, "subtitle")),
		e(str(d, "sim")), e(str(d, "variant")), e(str(d, "revision")), toc.String(),
		e(str(d, "disclaimer")), strings.Join(sources, "; "))

	body := []string{cover}
	for _, raw := range blocks {
		b, _ := raw.(obj)
		if str(b, "type") == "table" {
			body = append(body, renderTable(b))
		} else {
			body = append(body, renderSection(b))
		}
	}
	lang := str(d, "lang")
	if lang == "" {
		lang = "pt-BR"
	}
	return fmt.Sprintf(`<!doctype html><html lang="%s"><head><meta charset="utf-8">
<title>%s — %s</title>
<style>%s
%s</style></head><body>%s</body></html>`, e(lang), e(str(d, "title")), e(str(d, "subtitle")),
		fontFaces(), css, strings.Join(body, "")), nil
}

func findChrome() (string, error) {
	for _, c := range []string{
		"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
		"/Applications/Chromium.app/Contents/MacOS/Chromium",
		"/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
		"/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
	} {
		if exists(c) {
			return c, nil
		}
	}
	for _, n := range []string{"google-chrome", "chromium", "chromium-browser"} {
		if p, err := exec.LookPath(n); err == nil {
			return p, nil
		}
	}
	return "", fmt.Errorf("Chrome/Chromium not found: needed to print the PDF")
}

func run() error {
	outDir := flag.String("out-dir", "", "output directory")
	htmlOnly := flag.Bool("html-only", false, "write the HTML instead of the PDF")
	preview := flag.String("preview", "", "also write PNG pages to this directory (needs pdftoppm)")
	// Accept flags before or after the data file, like argparse.
	args := os.Args[1:]
	var data string
	var flagArgs []string
	for i := 0; i < len(args); i++ {
		a := args[i]
		if strings.HasPrefix(a, "--") {
			flagArgs = append(flagArgs, a)
			if !strings.Contains(a, "=") && a != "--html-only" && i+1 < len(args) {
				flagArgs = append(flagArgs, args[i+1])
				i++
			}
		} else if data == "" {
			data = a
		}
	}
	if err := flag.CommandLine.Parse(flagArgs); err != nil {
		return err
	}
	if data == "" {
		return fmt.Errorf("usage: go run scripts/build_checklist.go <aircraft.json> [--out-dir DIR] [--html-only] [--preview DIR]")
	}
	raw, err := os.ReadFile(data)
	if err != nil {
		return err
	}
	var d obj
	if err := json.Unmarshal(raw, &d); err != nil {
		return fmt.Errorf("%s: %w", data, err)
	}
	out := *outDir
	if out == "" {
		out = defaultOutDir()
	}
	if err := os.MkdirAll(out, 0o755); err != nil {
		return err
	}
	pdf, _ := filepath.Abs(filepath.Join(out, str(d, "output_name")))
	page, err := buildHTML(d)
	if err != nil {
		return err
	}
	tmp, err := os.MkdirTemp("", "checklist-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(tmp)
	pagePath := filepath.Join(tmp, "checklist.html")
	if err := os.WriteFile(pagePath, []byte(page), 0o644); err != nil {
		return err
	}
	if *htmlOnly {
		dst := filepath.Join(out, strings.TrimSuffix(str(d, "output_name"), filepath.Ext(str(d, "output_name")))+".html")
		if err := os.WriteFile(dst, []byte(page), 0o644); err != nil {
			return err
		}
		fmt.Println(dst)
		return nil
	}
	chrome, err := findChrome()
	if err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(context.Background(), 120*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
		"--allow-file-access-from-files", "--user-data-dir="+filepath.Join(tmp, "profile"),
		"--print-to-pdf="+pdf, fileURI(pagePath))
	if err := cmd.Run(); err != nil {
		return fmt.Errorf("chrome: %w", err)
	}
	fmt.Println(pdf)
	if *preview != "" {
		if _, err := exec.LookPath("pdftoppm"); err == nil {
			if err := os.MkdirAll(*preview, 0o755); err != nil {
				return err
			}
			if err := exec.Command("pdftoppm", "-png", "-r", "70", pdf, filepath.Join(*preview, "page")).Run(); err != nil {
				return err
			}
			fmt.Println(*preview)
		}
	}
	return nil
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
