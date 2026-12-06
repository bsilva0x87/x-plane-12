# Checklist JSON schema

Top level:

| field | meaning |
|---|---|
| `id`, `short` | slug and short type code (footer) |
| `organization` | footer + cover (cover line hidden when `logo_has_name: true`) |
| `logo` | file in `assets/` |
| `title`, `subtitle`, `sim`, `variant`, `revision` | cover block |
| `output_name` | PDF filename written to the AviTab charts folder |
| `disclaimer`, `sources[]` | cover footer — always cite POH + sim manual |
| `lang` | html lang (default pt-BR) |
| `blocks[]` | sections and tables, in print order |

Section block: `num` ("04", "E2"), `title`, `phase` (small right-aligned tag), `kind` (`normal` | `emergency`), `page_break` (start on new page), `toc` (default true), `end` (closing line), `items[]`.

Item types (one key decides the type):

- `{"c": "Mixture", "r": "IDLE CUTOFF"}`: numbered challenge/response. Optional `"memory": true`, `"xp": "..."` (sim note under the line), `"hw": "..."` (hardware binding note).
- `{"sub": "Short field"}`: sub-heading inside a block; numbering continues.
- `{"note": "..."}`: italic note. `{"xp": "..."}` on its own: an X-Plane 12 note.
- `{"warn": "..."}`: boxed caution line.

Table block: `{"type": "table", "num", "title", "header": [...], "rows": [[...]], "notes": [...]}`. The first column is bold and the second is a right-aligned number.
