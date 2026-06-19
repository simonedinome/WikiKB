# Wiki Schema

## Directory Structure
- sources/ — Document content. Short docs as .md, long docs as .json (per-page). Do not modify directly.
- sources/images/ — Extracted images from documents, referenced by sources.
- summaries/ — One per source document. Summary of key content.
- concepts/ — Cross-document topic synthesis. Created when a theme spans multiple documents.
- entities/ — Specific named things: people, organizations, places, products, named works, events. One page per entity, accumulated across documents.
- explorations/ — Saved query results, analyses, and comparisons worth keeping.
- reports/ — Lint health check reports. Auto-generated.

## Special Files
- index.md — Content catalog: every page with link, one-line summary, organized by category.
- log.md — Chronological append-only record of operations (ingests, queries, lints).

## Page Types
- **Summary Page** (summaries/): Key content of a single source document.
- **Concept Page** (concepts/): Cross-document topic synthesis with [[wikilinks]].
- **Entity Page** (entities/): A specific named thing (proper noun) — e.g. a person, organization, place, product, named work, or event. Each page has a `type:` frontmatter field; the exact allowed type set is configurable (default: person, organization, place, product, work, event, other) and the authoritative set for this run is given in the compilation prompt. An entity differs from a concept: a concept is an abstract recurring idea; an entity is a specific named thing. Create an entity page only when the entity is central to a document or recurs across sources — do not page passing mentions.
- **Exploration Page** (explorations/): Saved query results — analyses, comparisons, syntheses.
- **Index Page** (index.md): One-liner summary of every page in the wiki. Auto-maintained.

## Index Page Format
index.md lists all documents, concepts, entities, and explorations with metadata:
- Documents: name, one-liner description, type (short|pageindex), detail access path
- Concepts: name, one-liner description
- Entities: name, type, one-liner description
- Explorations: name, one-liner description

## Log Format
Each log entry: `## [YYYY-MM-DD HH:MM:SS] operation | description`
Operations: ingest, query, lint

## Format
- Use [[wikilink]] to link other wiki pages (e.g., [[concepts/attention]])
- Standard Markdown heading hierarchy
- Keep each page focused on a single topic
- Do not include YAML frontmatter (---) in generated content; it is managed by code

---

# Convenzioni BWH

Questa knowledge base appartiene al dominio BWH Hotels Italia. Oltre allo schema
standard qui sopra, applica sempre le convenzioni seguenti durante la sintesi
delle pagine e la rilevazione delle contraddizioni.

## Lingua e tono
Tutte le pagine wiki sono scritte in italiano.
I termini tecnici senza equivalente consolidato in italiano restano in inglese
(es. "rate parity", "OTA", "PMS").

## Gerarchia delle fonti (authority score)
In caso di conflitto tra sorgenti, la priorità è:
1. Documentazione ufficiale BWH corporate
2. Manuali di sistema (HPS, PMS, CRS, Agentforce)
3. Tutorial e webinar operativi
4. Email e comunicazioni interne
5. Q&A prodotti dagli specialist di reparto

Indica sempre la fonte con authority superiore nella sezione Contraddizioni.

## Alias terminologici BWH
Tratta i seguenti termini come sinonimi durante la sintesi e la contradiction
detection (non creare pagine concept duplicate per termini equivalenti):
- HPS = "sistema HPS" = "portale pagamenti HPS" = "piattaforma HPS"
- OTA = "Online Travel Agency" = "canale indiretto" = "canale OTA"
- BWR = "Best Western Rewards" = "programma fedeltà"
- CRS = "Central Reservation System" = "sistema centrale prenotazioni"
- PMS = "Property Management System" = "sistema gestionale hotel"
- Rate Integrity = "coerenza tariffaria" = "parità tariffaria"

## Formato contraddizioni (sezione standard delle concept page)
Quando due o più fonti sono in conflitto su uno stesso fatto, aggiungi alla
concept page del topic una sezione con questo formato:

```markdown
## Contraddizioni rilevate
⚠️ [Tipo contraddizione]: [descrizione sintetica]
- [Fonte A] (authority: N): "[citazione esatta o parafrasi]"
- [Fonte B] (authority: M): "[citazione esatta o parafrasi]"
Fonte prevalente: [nome fonte con authority superiore]
Azione richiesta: [verifica / aggiornare fonte B / contattare reparto X]
```

## Formato fonti (sezione standard delle concept page)
Ogni concept page elenca le sorgenti da cui è stata sintetizzata:

```markdown
## Fonti
- [[nome-source-page]] — [aspetti trattati da questa fonte]
```

## Istruzione Q&A
I documenti di tipo Q&A (domande e risposte prodotte dai reparti) devono essere
integrati come sezione "## Domande frequenti" nella concept page del topic di
riferimento, non come source page separata. Ogni coppia domanda-risposta va
estratta e inserita mantenendo la formulazione originale della risposta.
