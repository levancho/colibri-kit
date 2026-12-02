# Colibri Grid integration

Choose an integration before writing columns or renderers:

| Need | Implementation | Loading contract |
|---|---|---|
| Existing table with search, sorting, selection and pagination | `data-ui="datatable"` (`data-table` alias) | Normal UI controllers; inspect `colibri view datatable` |
| Editable virtual grid in a React application | `ColibriGrid` from `@colibri-kit/ui/react/grid` | React 18+, UI theme and `themes/grid.css`; packaged JS and TypeScript definitions |
| Full application workbench with grouping, pivoting, charts, import/export and undo/redo | Full Grid HTML / React gallery application | Source-distributed workbench controller and application wrapper; inspect all source dependencies |
| Hierarchical rows | Tree Grid HTML / React gallery application | Tree row model and its associated controller; verify the row-parent contract |
| FreeMarker or Thymeleaf output | `grid.ftl` / `grid.html` in `ai.l3v.colibri:colibri-templates` | Host template engine renders a semantic table; interactive enhancement is a separate browser integration |

Live examples and their actual sources: https://colibri-kit.io/grid/samples/. There are 17 examples with HTML and React views. Full application samples include Full Grid, Tree Grid, Trading Desk, Inventory and Editable Directory. Use the source viewer's file list and follow its imports; a JSX sample alone is not a complete standalone application. Do not bundle sample data, the property editor or chart dependencies unless the chosen integration uses them.

## Packaged React component

```jsx
import { useState } from 'react';
import { ColibriGrid } from '@colibri-kit/ui/react/grid';
import '@colibri-kit/ui/themes/colibri.css';
import '@colibri-kit/ui/themes/grid.css';

const columns = [
  { field: 'name', label: 'Name', editable: true, width: 220 },
  { field: 'budget', label: 'Budget', type: 'number', editable: true,
    validate: value => value >= 0 || 'Budget must be nonnegative' },
  { field: 'active', label: 'Active', type: 'boolean', editable: true },
];

export function Register() {
  const [rows, setRows] = useState([
    { id: 'project-1', name: 'Example project', budget: 250, active: true },
  ]);
  return <ColibriGrid label="Project register" columns={columns} rows={rows}
    onRowsChange={setRows} height={420} rowHeight={36} pinnedColumns={1}
    editorPresentation="inline" />;
}
```

- `rows` is controlled: update the owning state in `onRowsChange(nextRows, changes)`. Supplying `rows` without a callback gives a controlled view whose edits cannot persist. `defaultRows` seeds internal state once; it is not a reset or synchronization prop. Never mutate a row array in place.
- Row identity defaults to `row.id`; supply `getRowId(row)` for another key. IDs must be stable and unique. Column `field` values must be unique and address real row fields.
- Columns are read-only unless `editable` is true. Supported primitive types are `text`, `number`, `date` and `boolean`. `parse(input)` converts input and `validate(value,row)` returns success or an error message. Failed validation must not partially commit a multi-cell paste.
- `renderCell({row,column,value,commit,moveFocus,startEdit})` returns React content. `renderEditor({row,column,value,onChange,save,cancel})` owns a draft through the supplied callbacks. Return a component such as `<MoneyEditor {...props}/>` when an editor needs hooks. Keep draft state separate from committed rows.
- `rendererIsEditor` marks interactive cell content that edits directly. Preserve its focus/commit behavior instead of mounting a second competing controller.
- `query` filters the view. Numeric `height`, `rowHeight` and `overscan` tune the virtual viewport. `pinnedColumns` pins leading columns. Virtualization reduces rendered DOM, not the size or cost of loading the entire dataset. Server-side authorization, paging and persistence are host responsibilities.
- A ref exposes `focus`, `selectCell`, `selectRange`, `editCell`, `getVisibleRows` and `getSelection`. Row/column selection coordinates refer to the current filtered/sorted view, not original array indices.
- React owns the component DOM. Do not run `auto.js` on it. Confirm rerenders, controlled updates, StrictMode and unmount behavior in the host application.

The full prop definitions are in `src/react/grid.d.ts`, shipped under the package export. The checked-in guide is `docs/react-grid.md` when working inside the repository.

## Full workbench and custom editors

The Full Grid React example uses `<ColibriWorkbenchGrid columns={columns} rows={rows} onRowsChange={...}/>` from `site/src/grid/integrations/workbench-grid.jsx`. React owns the viewport, visible cells and application row state; the wrapper shares the workbench controller for grouping, selection and editing rules. Its row data, Projects/Participants column definitions and JSX cell renderers are visible in `site/src/grid/samples/react/full-grid.jsx`.

This wrapper is not exported as `@colibri-kit/ui/react/grid`. Its source includes browser-relative `/grid/` imports and shared controller assets. When adapting it, vendor the files named in the source viewer, preserve the load order and replace those paths to match the host application. The corresponding HTML example uses the workbench directly. Do not promise that importing the smaller packaged React grid enables pivoting or the complete workbench toolbar.

Workbench columns can use `itemRenderer`, `itemRendererFunction`, `itemEditor`, `itemEditorFunction`, `rendererIsEditor`, `validator` and React `renderCell`. Those factory/lifecycle contracts differ from the packaged React component's `renderEditor`/`validate` callbacks. Read the concrete example and `site/src/grid/grid.js` cell factories before implementing one; retain renderer-pool release, editor cleanup, commit/cancel and focus return.

Grouping, filters, sorting and virtualization may change visible row positions. Commit by stable identity. Preserve the supplied typed parsing and validation for clipboard edits, and treat Undo/Redo as committed data operations. CSV import can replace both columns and rows; the host must handle `onImport` accordingly. Theme changes must preserve committed edits, selection and history. The demo's local data and generated records are examples, not a persistence or backend service.

## Java template boundary

The Maven resource JAR provides `templates/colibri/freemarker/grid.ftl` and `templates/colibri/thymeleaf/grid.html`. They render a labelled semantic table with column metadata and escaped cell values. The host application provides FreeMarker/Thymeleaf and its model, authentication, validation and persistence. A template alone does not load a grid controller. Copy the matching example's browser enhancement and assets when interactive behavior is required; do not invent a Java grid widget API or an unsupported React/HTML adapter name.

## Validation that matters

For the selected integration check keyboard navigation and focus, editable/read-only fields, validation failures, multi-cell paste, typed values, custom editor save/cancel, filtering/sorting by row identity and narrow layouts. If using workbench features, also verify grouping/tree expansion, CSV import, Undo/Redo and that a theme change preserves edits. A 100,000-row sample demonstrates virtual rendering; it is not a performance guarantee for arbitrary renderers or devices.

Repository checks include `npm test`, Java rendering tests, `npm run build`, architecture checks, packed-consumer tests and the grid suites in `test/e2e/` (`grid-navigation`, `grid-gallery`, `grid-grouping`, `grid-tree`, `grid-workbench-editors`, `grid-editors`, `grid-inline`). Build once before starting browser tests; do not rebuild while they serve generated assets. Report browser, server and clipboard limitations precisely.
