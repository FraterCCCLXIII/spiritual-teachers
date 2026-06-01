# Spiritual Teachers Database

A Docusaurus-powered knowledge base of **365+ spiritual teachers** across Advaita Vedanta, Buddhism, contemporary nonduality, Sufism, Taoism, Christian mysticism, and more.

## View the site

```bash
npm install
npm start
```

Open [http://localhost:3456](http://localhost:3456) in your browser.

If the dev server fails with `EMFILE: too many open files` (common with 365+ pages), either raise the file limit first:

```bash
ulimit -n 10240
npm start
```

Or build and serve the static site instead (no file watcher):

```bash
npm run build
npm run serve
```

## Commands

| Command | Description |
|---------|-------------|
| `npm start` | Start local dev server with hot reload |
| `npm run build` | Build static site to `build/` |
| `npm run serve` | Serve the production build locally |

## Structure

Teacher profiles live as Markdown files with YAML frontmatter, organized by tradition:

```
advaita-vedanta/
buddhist/theravada/  zen/  tibetan/  chan/  mahayana/
contemporary-nondual/
sufism/  taoism/  christian-mysticism/  other-traditions/
```

Each folder uses `_category_.json` for Docusaurus sidebar labels. See [TAXONOMY.md](./TAXONOMY.md) for the full schema.

## Maintenance scripts

```bash
python3 scripts/update_indexes.py      # Regenerate category index pages
python3 scripts/update_root_index.py   # Update master index counts
python3 scripts/fix_yaml_frontmatter.py  # Fix YAML parsing issues
python3 scripts/generate_teachers.py   # Batch-generate teacher pages
```
