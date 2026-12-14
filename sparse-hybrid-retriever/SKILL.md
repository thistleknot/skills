---
name: sparse-hybrid-retriever
description: >
  Sparse-first hybrid retriever that stores NO document text, built so its construction never scans the corpus: 6.3 MB of
  lexical column against 47.1 MB in the old store (87% smaller) for 200 papers. "Sparse" here means a pgvector sparsevec over
  the pieces of a capped BPE tokenizer (## marker) trained on a SAMPLE of the corpus: the sample's words with 3 <= df <= N/2
  (no hapax, nothing in over half the sections) train the tokenizer, vocabulary = surviving-word count x sigma 1, so any
  unseen word still encodes into known pieces and the build never needs a rebuild or a full table scan. Each section stores
  saturated BM25 tf per piece (k1 1.5, b 0.75), idf on the query side with Lucene idf ln((N-df+0.5)/(df+0.5)+1), so an
  inner product with idf x query-tf equals Okapi BM25 exactly. The TOKENIZER decides what a term is: the corpus-trained BPE
  matches whole-word BM25 (Q R@10 0.97), keeps full R@10 on papers the build never saw (0.94 against 0.88 for a frozen
  whole-word vocabulary), and needs no corpus-wide pass; fixed pretrained atto vocabularies of 250 or 1,000 tokens fail
  (R@10 0.30 to 0.45), atto 1-3 grams are 9x too big, lemmas and MMR term selection added nothing. Top 50 are hydrated
  from the Markdown file and reranked by exact BM25 recomputed from the text, then by whole-word adjacency. The dense
  channel is kept: an extractive-summary embedding (embeddinggemma, truncated, stored as halfvec) fused by RRF at a low
  weight; it lifts rank 1 by one to three items on headings and paraphrases and costs rank 1 on questions. Pointer plus
  an 8-byte hash replace the text. Also covers chunking with data-derived limits (log, median, MAD) and precision and
  recall evaluation. Use when shrinking a RAG store, replacing a text column with a pointer, building a BM25 sparsevec
  without scanning the table, or choosing a tokenizer for Postgres/pgvector. Trigger on "sparsevec", "sparse hybrid",
  "BM25 vocabulary", "capped BPE", "atto tokenizer", "pointer store", "no text column", "extractive summary embedding",
  "halfvec", "adjacency rerank", "bm25 rerank", "store size".
status: staged
last_validated: 2026-12-11
supersedes: []
superseded_by: null
validation_method: session
---

# Sparse hybrid retriever: sample-trained BPE sparsevec (BM25) plus a small dense summary embedding, end to end

## Space saved (read this first)

**Recommended design (operator, 2026-12-11): a capped BPE sparsevec trained on a sample (no corpus scan to build), BM25 recomputed exactly on the top 50, plus the dense summary embedding at a low RRF weight. Lexical column 6.3 MB instead of 47.1 MB for the same 200 papers: 87% saved; with the dense column in it (below) about 70% saved.**
The point of the BPE is scaling, not quality: it ties whole-word BM25 and is the only variant that needs no full table scan and covers words the build never saw. The whole-word top-5,000 vocabulary is smaller (3.1 MB, 93% saved) but needs a frequency pass over the corpus to build and cannot represent new words.
Sparsevec alone is the floor: a dense channel has to beat it to earn its bytes. On this pilot it lifts one to three items at rank 1 on headings and paraphrases and costs rank 1 on questions (below); the operator keeps it, with embeddinggemma:300m cut to 384 d (the MiniLM width) as halfvec.

Basis: sum of column payload bytes (`pg_column_size`) of the store's three heavy columns (text, dense vector, sparse vector) against the pilot's columns. Measured in Postgres with pgvector 0.8.1; row headers, pointer columns and indexes are excluded from both sides unless stated.

```
BEFORE  store, 17,059 chunk rows   text 14,788,979 + embedding(256 d fp32) 17,556,580 + bm25 sparsevec 14,720,235 = 47,065,794 B
AFTER   pilot, 4,003 section rows  lexical sparsevec 3,148,462 B (787 B/section, V = 5,000 terms)      + optional dense column per piece (10,056 pieces)
```

| Configuration | Dense bytes | Total | Share of before | Saved |
|---|---|---|---|---|
| **sparsevec only, capped BPE** (recommended: no corpus scan to build, covers unseen words) | 0 | **6,292,716** (1,572 B x 4,003 sections) | **13.4%** | **86.6%** |
| sparsevec only, whole-word top-5,000 (smallest at this size, needs a frequency pass) | 0 | 3,148,462 | 6.7% | 93.3% |
| **BPE + halfvec(384), embeddinggemma truncated (recommended with the dense channel)** | 7,803,456 (776 B x 10,056 pieces) | **14,096,172** | **29.9%** | **70.1%** |
| whole-word top-5,000 + halfvec(384) | 7,803,456 | 10,951,918 | 23.3% | 76.7% |
| + halfvec(64) | 1,367,616 | 4,516,078 | 9.6% | 90.4% |
| + halfvec(128) | 2,654,784 | 5,803,246 | 12.3% | 87.7% |
| + halfvec(256) | 5,229,120 | 8,377,582 | 17.8% | 82.2% |
| + halfvec(512) | 10,377,792 | 13,526,254 | 28.7% | 71.3% |
| + halfvec(768) | 15,526,464 | 18,674,926 | 39.7% | 60.3% |
| + vector(768) fp32 | 30,932,256 | 34,080,718 | 72.4% | 27.6% |

halfvec size = (2 bytes x dimensions + 8) per row; the 768 and 256 sizes were measured, the others follow the same formula. The text column (14.8 MB, files already on disk) and the move from 17,059 chunk rows to 4,003 section rows account for the saving.

### What the dense channel adds (it is the lift over sparsevec alone that decides)

Three query sets, one gold section each. H = 20 section headings; Q = 30 questions written by a 2B model from the gold section's own text (69% of their words occur in it); P = 30 paraphrase questions meant to avoid the section's words, but 66% of their words still occur in it, so P is NOT a clean meaning-only test. One question = 3.3 points, one heading = 5.

```
R@1 / R@10                         H headings    Q questions   P paraphrases
sparsevec alone (control)          .20 / .50     .80 / .97     .57 / .93
sparsevec + adjacency rerank       .25 / .55     .87 / .97     not run
RRF + nomic dense, w 0.25 to 0.5   +.05 / +.05..+.10   -.03..-.10 / .00   +.07..+.10 / .00..+.03   (lift over control)
RRF + nomic dense, w 1.0           +.00..+.05 / +.10..+.15   -.07..-.17 / -.03..-.07   +.07 / .00..+.03
```

- Dense sizes 768, 512 and 256 differ by one or two items on every set: **512 is not shown to beat 256 or 768** once fused.
- The only lift is one or two items at rank 1 on headings and paraphrases, and up to three headings at R@10 when the dense list gets full weight; on questions every fused setting is at or below sparsevec alone at rank 1.
- The adjacency rerank gave question R@1 0.80 to 0.87 with no extra column. The questions were written from the section text, so adjacent word pairs from them occur in the answer by construction; treat that lift as an upper bound.

Encoders tried for the dense channel, same summaries and queries, fp16 round trip (= halfvec), hybrid = RRF with the Postgres sparsevec channel:

| Encoder (dimensions, halfvec bytes per row) | Q dense R@10 | Q hybrid R@1 / R@5 / R@10 | H hybrid R@10 |
|---|---|---|---|
| nomic-embed-text truncated to 256 (520) | 0.83 | 0.70 / 0.90 / 0.93 | 0.60 |
| MiniLM-L6 384 d (776) | 0.80 | 0.67 / 0.87 / 0.90 | 0.55 |
| **embeddinggemma:300m (ollama, 768 d native, 307.58M parameters, confirmed with `ollama show`) cut to 384 (776), operator's choice** | 0.80 | 0.60 / 0.80 / 0.83 | 0.65 (H R@1 0.30) |
| the same, cut to 256 (520) | 0.80 | 0.60 / 0.83 / 0.83 | 0.60 (H R@1 0.30) |
| the same, cut to 128 (264) | 0.73 | 0.70 / 0.83 / 0.87 | 0.60 (H R@1 0.30) |
| the same, cut to 64 (136) | 0.67 | 0.67 / 0.77 / 0.90 | 0.55 (H R@1 0.25), dense-alone H R@10 0.30 |
| (retired: ollama `embeddinggemma-2:270m` is a different model, `gemma-embedding2`, 512 d native; its 2026-12-11 rows are discarded) | | | |
| m2v-minilm-l6-256, static (520) | 0.50 | 0.47 / 0.70 / 0.87 | 0.55 |
| m2v-jina-v5-nano-256, static, the graph repo's section model (520) | 0.23 | 0.27 / 0.73 / 0.87 | 0.50 |

Static model2vec encoders fail as the dense channel. 64 d is clearly worse than 128 d (about four to five questions); 128, 256, 512 and 768 are not separable at this sample size. Sparsevec alone: Q R@1 / R@5 / R@10 = 0.80 / 0.90 / 0.97, H R@10 = 0.50.

- **Not counted in the saving:** the store's HNSW index (205 MB for the whole 161,389-row store, about 1.27 KB per row, so about 22 MB for these 17,059 rows by proportion, an estimate). The pilot uses exact scans, which is fair at 10,000 rows. A sparsevec HNSW index built at dimension 15,687,750 with at most 200 non-zeros per row; the limit is about 1,000 non-zeros per row, not dimensions.
- Pointer and hash columns add about 0.1 MB for the section rows (estimate) and 0.36 MB if rows are per piece.
- Measured on 200 papers; bytes per retrievable unit should hold at scale, recall has not been measured beyond 200 papers.

## What "sparse" means here

Sparse is not one thing; four separate choices make the sparse channel, and each has a measured answer.

| Choice | What it decides | Chosen | Measured against |
|---|---|---|---|
| **Tokenizer** | What one "term" is, so what one axis of the vector is | Whole words (`[a-z0-9]+`) | atto token ids as terms, 250 and 1,000 tokens (top-30 salient words per section): Q R@10 0.30 and 0.45 against 0.65 to 0.80 for words, because one word becomes about 4 sub-word pieces that collide across words. atto 1-3 grams (full text, cap 200): H R@10 0.65 (ties BM25) but 9.4x the non-zeros and a 15.7 MB column, bigger than the store's own sparse column. atto tokens inside the adjacency rerank: Q R@1 0.77 against 0.87 for words, H R@1 0.15 to 0.20 against 0.25: no gain. **Corpus-trained capped BPE** (the `sparsevec-lexsem-graph` recipe: `##` marker, survivors 3 <= df <= N/2, vocab = n_terms x sigma, sigma 1; the fixed 250 and 1,000-token vocabularies above are NOT this): ties whole-word BM25 (Q R@10 0.97; H R@10 0.65 at a full-corpus tokenizer, 0.60 at a 25% sample, 0.50 at 10%) at 169 to 188 non-zeros per section (1,365 to 1,517 bytes per row) against 98 (803) for whole-word top-5,000. Typo battery (one adjacent-letter swap in one word, 90 question and 56 heading variants): BPE sigma 1 Q R@1/R@10 0.81/0.97, H R@10 0.45; whole-word top-5,000 0.74/0.94, 0.41; whole-word full vocabulary 0.80/0.97, 0.52: the expected typo advantage over whole words is not shown |
| **Eligibility and selection** | Which terms get an axis | Straight corpus scoring, no MMR: document frequency 2 <= df <= N/2, then relevance idf x ln(1+cf), top V = 5,000 | V=2,000 too small (Q R@10 0.80); V=5,000 matches full BM25 (0.97). MMR vs plain top-relevance at V=5,000: Q R@5 0.90 vs 0.87, H R@10 0.50 vs 0.55; tied at V=10,000: MMR not shown to help, so it is off by default |
| **Weighting** | What number goes on each axis | BM25 term weight stored document-side (k1 1.5, b 0.75), 1.0 on the query side, so `<#>` equals BM25. BM25 is the weight, not the selector | SQL top-10 equals numpy BM25 for 49 of 49 queries |
| **Normalisation of terms** | Whether word forms merge | None (no lemma) | WordNet lemmas: R@10 0.67 against 0.80 |
| **Second stage** | What reorders the top 50 | Adjacency and proximity of the query's whole words in the hydrated section text | Q R@1 0.80 to 0.87; H R@1 0.20 to 0.25 |

The same idea applies to the dense (embedding) side, where "small" is achieved by dropping what does not help, not by a different method: embed an **extractive summary** instead of the full text (no measured loss against embedding the original), **truncate** the vector (Matryoshka-style: cut, then renormalise) and store it as **halfvec** (no measured loss). A 768-d fp32 column costs 3,076 bytes per row; halfvec(256) costs 520. Both channels are scored by inner product, which is why RRF can fuse them without comparing score scales. The dense channel is optional because it does not beat sparsevec alone on this pilot. Untested: learned sparse embeddings (for example NeuML `atto-17m-8192d-sparse-embeddings`) as an alternative sparse channel.

Evidence status: measured on a 200-paper pilot (4,003 sections, 10,056 pieces), 20 heading queries, 30 model-written questions and 30 model-written paraphrases, one gold section each. Differences under about 15 points are noise at that size. Every number is tagged with where it was measured. Reference implementation: `D:\c\arxiv_id_lists\.tmp\pilot\` (scratch, not a package): `eval_encoders.py`, `eval_rrf_lift.py`, `eval_adjacency.py`, `eval_dense_dims.py`, `eval_vocab_mmr.py`.

## 1. The design in one paragraph

Per section of a paper the database stores: a pointer `(paper_id, section_idx)`, an 8-byte hash, and a sparsevec over a
frozen vocabulary of eligible terms. It stores no text. At query time the sparse channel ranks sections, the top 50 are
hydrated (the API re-reads the Markdown file and re-splits it with the same frozen limits) and reordered by whole-word
adjacency, and the winning section is returned. A hash that differs from the stored one means the file changed; serve the
current text, flag it stale, queue a re-ingest. **Optional dense channel:** per piece, a halfvec of the extractive
summary's embedding, fused with the sparse list by reciprocal rank fusion (RRF) at a low weight. The pilot did not show it
beating the sparse channel alone, so it is off by default, and the extractive summary is only needed if it is on.

```
ingest:   file -> sections -> pieces -> hash , terms -> sparsevec                       [text discarded]
          (optional) piece -> extractive summary -> embedding -> halfvec
query:    q -> sparse rank (top 50) -> hydrate -> adjacency rerank -> pointer -> section text (+ stale flag)
          (optional) q -> dense rank -> RRF with the sparse list before hydration
```

## 2. Concepts (each one is used by the pseudocode in section 3)

| Concept | Plain meaning | Role here | Recommended implementation (example, not the only choice) |
|---|---|---|---|
| **Log transform** | Replace each value x by ln(x). Right-skewed sizes become roughly symmetric. | Block lengths run from 7 to millions of characters; a mean would follow the outliers. | `numpy.log` |
| **Median** | Middle value; half the data is below it. | Centre of the log block length; exp(median) = typical block size M. | `numpy.median` |
| **MAD** (median absolute deviation) | Median of |x - median|. A spread measure that outliers cannot move. | Spread of the log block length; sets the upper size limit T. Not scaled by 1.4826 here. | `numpy.median(np.abs(x - m))` |
| **Size limits M and T** | M = exp(median), T = exp(median + 2 x MAD), both in characters. | M: merge floor and overlap size. T: longest piece allowed. Frozen after the first derivation. | derive once, write to `build.json` |
| **Block** | Text between blank lines. | The unit whose length is measured. | `re.split(r"\n\s*\n", text)` |
| **Section** | Text between two Markdown headings (any level), ignoring headings inside code fences. | The retrieval unit; headings are the author's own boundaries. | line scan with a fence toggle |
| **Piece** (pseudo-section) | A section, or one part of a section longer than T. | One stored row. | `RecursiveCharacterTextSplitter` (LangChain) |
| **Overlap and de-overlap** | Cut with overlap so each cut lands on a natural boundary, then trim the repeated text so pieces concatenate back to the section. | No duplicated text; reconstruction ratio 0.997 measured. | trim longest suffix of piece i equal to a prefix of piece i+1 |
| **Pointer + short hash** | Address `(paper_id, section_idx, part_idx)` plus `blake2b(piece, digest_size=8)`. | Locates the text and notices a changed file. A staleness signal, not a security check. | `hashlib.blake2b` |
| **Extractive summary** | Pick the highest-scoring whole sentences of the piece, in original order. | The text that is embedded; keeps the piece's vocabulary, drops filler. | smmry (`C:\Users\user\Documents\dev\smmry`), see section 3.3 |
| **Document frequency (df)** | Number of sections containing a term. | Eligibility band: df < 2 matches nothing else; df > N/2 does not discriminate. | `CountVectorizer` + column sums |
| **IDF** | ln(N/df) + 1 (or the BM25 form). Rare terms weigh more. | Term relevance and BM25 weight. | numpy |
| **BM25** | tf x idf with tf saturation and length normalisation: idf * tf*(k1+1) / (tf + k1*(1 - b + b*dl/avgdl)), k1 = 1.5, b = 0.75. | Lexical score; stored as the document-side weight so a plain inner product equals BM25. | scikit-learn counts + scipy.sparse |
| **MMR** (maximal marginal relevance) | Greedy selection: score = lambda * relevance - (1 - lambda) * max similarity to what is already chosen. | Pick vocabulary terms that are relevant and not redundant. lambda 0.7 is a convention, untuned. | numpy, 96-d random projection of term vectors |
| **mmr-dst** | The MMR lane family in the `mmr-dst` skill: salient terms (diverse within one document) and differentiating terms (diverse across documents). | Source of the idea. Its per-document, maximum-distance selection was NOT used: see section 5. | `C:\Users\user\.skills\mmr-dst` |
| **Sparsevec** | pgvector type storing only non-zero entries: `{index:value,...}/dim`, 1-based indexes. | The lexical column. Inner product operator `<#>` returns the negative dot product. | pgvector 0.8.1 |
| **Tokenizer** | Splits text into sub-word pieces with integer ids. | Candidate for sparse term identity; measured and rejected, section 5. | Hugging Face `tokenizers` + `NeuML/atto-9k-16d` (1,000 tokens) |
| **Lemma** | Dictionary base form (models -> model). | Candidate to merge word forms; measured no gain. | `nltk` `WordNetLemmatizer` |
| **Static vs contextual embedding** | A static model averages per-token vectors (no word order, no context); a contextual model reads the whole text. | Decides whether the dense channel works at all, section 5. | static: `model2vec`; contextual: ollama `nomic-embed-text` |
| **Centre and unit-normalise** | Subtract the corpus mean vector, then divide by length. | Cosine becomes a dot product; removes the shared direction. | numpy |
| **Adjacency rerank** | Score a candidate by how many of the query's word pairs appear next to each other, in order, plus how many query words sit inside the tightest window of 12 words. | Second stage over the sparse top 50, computed on the hydrated text, so it adds no stored bytes. score = bm25 / max bm25 + alpha x (bigram share + window share), alpha 1.0. | numpy, plain token lists |
| **RRF** (reciprocal rank fusion) | score = sum over lists of 1/(60 + rank). | Merges dense and sparse lists without comparing their score scales. | numpy |
| **Precision@k, recall@k** | Share of the top k that is relevant; share of relevant items found in the top k. | With ONE gold section per query, recall@k equals hit@k and precision@k equals hit@k / k. State this beside every table. | numpy |

## 3. Pseudocode, grounded in the concepts

### 3.1 Derive the size limits (concepts: block, log transform, median, MAD)

```
Require: a sample of Markdown files, filtered the way the ingest filters them
blocks   = [len(b) for each file for b in blocks(file) if len(b.strip()) >= FLOOR]   # FLOOR = 1; 20 is the alternative
lg       = ln(blocks)
m        = median(lg)
mad      = median(|lg - m|)
M        = exp(m)               # typical block
T        = exp(m + 2 * mad)     # upper size limit
Guarantee: write {M, T} to build.json and never re-derive at read time.
WHY frozen: pieces must be byte-identical at ingest and at hydration, or every stored hash goes stale.
Measured (200 papers): M = 250, T = 1,654 chars. Full folder (2,396 papers): M = 264, T = 1,769. FLOOR = 20 gives T = 1,483.
```

### 3.2 Sections, pieces, pointers (concepts: section, piece, overlap, de-overlap, pointer + hash)

```
sections = split on a heading line (^#{1,6}\s+) that is NOT inside a ``` fence; drop empty bodies
sections = merge each section forward until len(section) >= M        # keep the first heading as the title
for each section:
    if len(section) <= T:  pieces = [section]
    else:                  pieces = cut(section, size=T, overlap=M) then de-overlap
for each piece:  pointer = (paper_id, section_idx, part_idx);  hash = blake2b8(piece)
Maintain: the same file and the same {M, T} always give the same pieces (measured: three runs byte-identical).
Measured: 4,003 sections -> 10,056 pieces; piece length p10 456 / p50 1,167 / p90 1,538 / max 1,653.
Hydration cost: one whole-paper split p50 14 ms, p95 50 ms (200 papers).
```

Cut mid-word only as the splitter's last resort (`RecursiveCharacterTextSplitter` tries `\n\n`, `\n`, space, then characters).

### 3.3 Extractive summary (concepts: extractive summary, IDF-style frequency scoring)

```
n         = max(1, round(len(piece) / 107.25 * 0.66))     # 107.25 chars per sentence is the operator's figure; 0.66 the kept share
sentences = abbreviation-aware sentence split
words     = lowercase alphanumerics, plural stripped, synonyms folded, simple words removed
freq      = count of each word over the piece
score(s)  = sum of freq[w] for words w in s with freq[w] > 1
summary   = the n highest-scoring sentences, emitted in ORIGINAL order (ties: earlier wins)
Guarantee: a piece with n or fewer sentences is returned whole.
```

Trap: the cloned smmry repo's Python `summarize.py` never adds words to its word tree (`Bst.add` has no caller), so
every sentence scores 0 and it returns the first N sentences. Verified on its own `testdata/quarrel`. Use the repo's
sentence splitter and word lists and implement the scoring above (`smmry_summary.py` in the pilot).
Measured: the summary kept 92% of the characters (mean 991 of 1,079), a mild cut. A lower ratio (0.5) was not tested.
Untested option: dividing the score by sqrt(sentence word count) so long sentences do not win by length.

### 3.4 Eligible terms and the vocabulary (concepts: df band, IDF, MMR, relevance)

```
terms     = word tokens of each section   (word form; no lemma, no tokenizer; see section 5)
eligible  = terms with 2 <= df <= N/2                         # N = number of sections
relevance = idf(t) * ln(1 + cf(t))   scaled to 0..1           # cf = total count in the corpus
chosen    = the V eligible terms with the highest relevance   # V = 5,000 (10,000 also tested). Straight scoring, no MMR.
Guarantee: write the ordered term list, N, k1, b, avgdl and the BM25 idf of each term to lex_vocab.json; position = dimension.
```

BM25 is the weight stored per section (3.5), not the selector.

**Scaling.** The only corpus-wide work is counting df and cf, one pass over the tokens. The counters are additive per paper, so
a new paper adds to them and nothing is rescanned; the vocabulary is frozen between rebuilds, and ingest and query never
scan the corpus. The selection step itself (rank terms, keep V) took 0.02 s on 4,003 sections (counting time was not
measured). If even the counting pass is too costly, build the vocabulary and the idf from a random sample of sections
(`eval_sample_vocab.py`, mean of 3 seeds, scoring all sections):

```
sample of sections   Q R@10   H R@10   chosen terms shared with the full scan
100% (4,003)          0.97     0.55     1.00
50%                   0.96     0.53     0.89
25%                   0.93     0.50     0.83
10%                   0.90     0.52     0.74
5%                    0.84     0.42     0.57
```

A 25% sample costs about one question at R@10 on Q; 10% costs about two; 5% is clearly worse. At 4,003 sections the sample
is small; the loss at a given share should shrink as the corpus grows, but that was not measured.

Optional dispersion (MMR) variant, off by default: give each eligible term a tf-idf column over sections, random-project to
96 d and unit-normalise, then repeat V times picking the term maximising 0.7 x relevance - 0.3 x max cosine to the terms
already chosen. It tied plain top-V by relevance in the pilot (section 5). Context of that closure: 200 papers, V = 5,000
and 10,000; re-test when the corpus or V changes. It is also the costly part: it needs the term vectors for every eligible term.

### 3.5 Sparsevec per section (concepts: BM25, sparsevec)

```
for each section, over chosen terms only:
    tf(t)  = count of t in the section ; dl = sum of tf(t) over chosen terms
    w(t)   = idf_bm25(t) * tf*(k1+1) / (tf + k1*(1 - b + b*dl/avgdl))
    row    = sparsevec of {position(t)+1 : w(t)} / V
query:   q = sparsevec of {position(t)+1 : 1.0} for each DISTINCT query word t that is in the vocabulary
score  = -(row <#> q)        # equals BM25 over the chosen vocabulary
Require: the query uses the same word tokenisation as ingest. Unseen terms are dropped, not added.
```

Verified in Postgres 0.8.1 (`pilot.section_lex`): SQL top-10 equals the numpy BM25 top-10 for 49 queries (max score
difference 5.8e-05, id overlap 10/10). An HNSW index on a sparsevec column built at dimension 15,687,750 with at most
200 non-zeros per row (pgvector limits an index by non-zeros per row, about 1,000, not by dimension).

### 3.6 Dense channel, OPTIONAL (concepts: static vs contextual embedding, centre and unit-normalise)

```
vector(piece) = embed("search_document: " + summary(piece))     # contextual encoder, 768 d
vector(piece) = first d of it (128 to 512), minus the corpus mean, divided by its length, stored as halfvec(d)
vector(query) = the same, from embed("search_query: " + query)
section score = max over its pieces of cosine(vector(query), vector(piece))
```

Needs the extractive summary of 3.3. Skip this stage and 3.3 entirely for the recommended sparse-only store.

### 3.7 Retrieve (concepts: adjacency rerank, RRF optional, pointer, hash)

```
sparse_list = top 50 sections by -(row <#> q)
(optional)  dense_list = top 50 by section score; candidates = top 50 by sum over lists of w / (60 + rank), w = 1.0 sparse, 0.25 dense
hydrate     = re-split each candidate's file with {M, T}; stale = any part hash differs from the stored hash
rerank      = sort the fused top 50 by bm25(c)/max bm25 + 0.5 * dense(c) scaled 0..1 in the candidates       # BM25 stays the sort key; dense is a term inside it
            (adjacency, alpha 1.0 window 12, is optional: no gain in the end-to-end run)
pointer     = best section by rerank score; return its text
```

**End-to-end result of the intended approach (`eval_e2e.py`, 200 papers, R@1 / R@10; H 20 headings, Q 30 questions, P 30 paraphrases).** Build from a 25% sample of sections (tokenizer, idf, avgdl; 0.8 s against 2.4 s for all sections), every section indexed under that frozen build, gemma 300m cut to 384 d:
```
CONTROL whole-word BM25, full scan              H 0.15/0.65 | Q 0.83/0.97 | P 0.60/0.97
BPE built from the 25% sample (sparse alone)    H 0.25/0.65 | Q 0.83/0.97 | P 0.63/0.97
  + adjacency rerank of the top 50              H 0.25/0.60 | Q 0.83/0.97 | P 0.60/0.93
  + dense RRF w=0.25, fused order               H 0.35/0.75 | Q 0.70/0.97 | P 0.63/0.97
  + dense RRF, then sort by BM25 (any w)        H 0.25/0.60 | Q 0.83/0.97 | P 0.60/0.93   (dense is inert)
  BM25 + 0.5 x dense inside the sort            H 0.30/0.75 | Q 0.83/0.93 | P 0.70/0.97
  BM25 + 1.0 x dense inside the sort            H 0.35/0.75 | Q 0.77/0.93 | P 0.77/0.97
```
Reading: the sample-built BPE ties the full-scan whole-word control, so the scaling claim holds at no quality cost. Sorting the fused top 50 by BM25 alone discards the dense channel (identical rows for every weight); adjacency did not help here (one heading and one paraphrase lost at R@10). Putting dense INSIDE the sort (BM25 + 0.5 x dense) keeps question R@1 and gains two headings at R@10 and two paraphrases at R@1, but every difference is two items or fewer, so it is not separable from sparse alone at this n.

**Weighted RRF sweep (operator's form, 2026-12-11): score = (1-w)/(60+rank_lexical) + w/(60+rank_dense), w = dense weight; precision@k = hits / k with one gold section per query, so P@k is recall / k.**
```
                    H (20) R@1 R@5 R@10 MRR     Q (30) R@1 R@5 R@10 MRR     P (30) R@1 R@5 R@10 MRR     all-80 MRR
lexical (w=0)           .25 .55 .65 .385            .83 .97 .97 .892            .63 .83 .97 .714            0.699
w=0.33                  .30 .65 .75 .465            .70 .87 .87 .771            .63 .90 .97 .741            0.683
w=0.50                  .35 .65 .75 .503            .60 .80 .87 .718            .67 .90 .97 .771            0.684
w=0.66                  .30 .65 .70 .444            .63 .77 .83 .693            .63 .90 1.0 .749            0.652
dense (w=1)             .35 .50 .55 .432            .63 .73 .80 .669            .73 .83 .93 .789            0.642
```
Same sweep with the gemma vectors cut to 512 d (halfvec 1,032 B per piece, 10.4 MB for the 10,056 pieces):
```
                    H (20) R@1 R@5 R@10 MRR     Q (30) R@1 R@5 R@10 MRR     P (30) R@1 R@5 R@10 MRR     all-80 MRR
lexical (w=0)           .25 .55 .65 .385            .83 .97 .97 .892            .63 .83 .97 .714            0.699
w=0.33                  .35 .60 .70 .466            .77 .87 .87 .804            .63 .90 .97 .751            0.700
w=0.50                  .35 .60 .70 .474            .67 .83 .87 .752            .60 .90 1.0 .731            0.675
w=0.66                  .30 .60 .65 .444            .67 .80 .83 .727            .63 .90 1.0 .751            0.665
dense (w=1)             .30 .50 .55 .409            .63 .73 .80 .675            .70 .83 .93 .773            0.645
```
At 512 d, w=0.33 is the first cell that breaks even with lexical on MRR (0.700 against 0.699): headings gain 2 at R@1 and 1 at R@10, paraphrases gain 2 at R@5, questions lose 2 at R@1 and 3 at R@10. It is a tie, not a gain, and it costs 10.4 MB of dense column against 6.3 MB of lexical column.

Verdict: no weight beats lexical alone overall. Dense helps headings (up to +2 at R@10) and paraphrase R@5 (+2), and costs 4 to 9 questions at R@1; every weight is below lexical on question-weighted MRR. This matches the `sparsevec-lexsem-graph` guard that a fused weak arm lands below the strong arm, and closes its open weighted-RRF item for this corpus: w=0.33 is the least costly weight, not a gain. Dense stays a low-weight option; the dense-alone arm wins only paraphrase R@1 (0.73 against 0.63).

**Exact BM25 rerank (operator, 2026-12-11).** The skill `sparsevec-lexsem-graph` has no rerank step; it only uses exact BM25 as ground truth for the HNSW `ef` sweep. The rerank is therefore defined here: for the top 50, ignore the stored vector, re-tokenize the hydrated section text with the same BPE tokenizer, and recompute BM25 straight from the formula, then sort by it. Formula = the ingest incumbent (`ingestion/_migrate_bm25_sparsevec.py compute_doc_vector`): k1 1.5, b 0.75, idf = ln((N-df+0.5)/(df+0.5)+1), tf saturation tf(k1+1)/(tf + k1(1-b+b*dl/avgdl)). Two deliberate differences from the incumbent: exact BPE piece ids replace the 16,000 signed hash buckets (no collisions), and idf sits on the query side. Because stage 1 and the rerank are the same formula, the rerank changes the order only when the stored vector is stale or a vocabulary cut dropped a term; it is the staleness check and the tie-break, not a quality gain (`check_bm25_rerank.py`: 80 queries, max difference 1.4e-14, identical top-50 order 80/80).

Dense weight 0.25 hurt questions least (R@1 down by one item) while keeping the heading and paraphrase gains; weight 1.0 cost up to five questions at rank 1.

## 4. Examples used (named, replaceable)

| Role | Example used | Alternative |
|---|---|---|
| Splitter | `langchain_text_splitters.RecursiveCharacterTextSplitter` | any recursive splitter |
| Counting / BM25 | `sklearn.feature_extraction.text.CountVectorizer`, `scipy.sparse` | `rank_bm25`, Postgres `tsvector` |
| Sparse column | pgvector 0.8.1 `sparsevec` | any inverted index |
| Dense encoder | ollama `nomic-embed-text` (768 d), prefixes `search_document:` / `search_query:` | embeddinggemma, a 256-d encoder |
| Tokenizer (rejected for terms) | `NeuML/atto-9k-16d` (1,000 WordPiece tokens); `NeuML/atto-836-8d` has 250, the front of the same vocabulary | any WordPiece or BPE |
| Lemmatizer (no gain) | `nltk` WordNetLemmatizer with the `wordnet` corpus, noun then verb then adjective | spaCy `en_core_web_sm` |
| Summariser | smmry (`thistleknot/smmry`) sentence splitter and word lists | any extractive scorer |

## 5. What was measured (pilot, 200 papers, n=20 headings, n=30 questions)

| Question | Result | Verdict |
|---|---|---|
| Embed the summary or the original piece? (nomic, same encoder both sides) | Q: R@10 0.87 vs 0.87; H: R@10 0.60 vs 0.60 | **Summary matches the original** |
| Exact BM25 rerank: recompute from hydrated text over BPE pieces vs the stored sparsevec inner product (50 candidates, 20 headings + 30 questions + 30 paraphrases) | max abs score difference 1.4e-14; top-50 order identical for 80 of 80 queries | **The stored BPE sparsevec reproduces the incumbent BM25 formula exactly; the rerank is exact.** Same-formula check, not a quality test |
| Static encoder (model2vec) as the dense channel | R@10 0.17 (original), 0.23 (summary) on Q; 0.00 on H; RRF with it fell below BM25 alone | **Does not work for this task** |
| Atto token ids as the sparse term identity (250 vocab) | Q R@10 0.30, nnz 73 vs word ids 0.65 | Rejected: ~4 pieces per word collide in 250 buckets (55 tokens appear in over half the sections) |
| Atto token ids, 1,000 vocab | Q R@10 0.45 vs word ids 0.65 | Better, still 20 points under word ids |
| Atto 1-3 grams of full text, capped at 200 non-zeros | hit@1 0.55 vs 0.64 for word unigrams at the same cap; 15.7 MB payload alone | Rejected: 74% of non-zeros were sub-word fragments |
| Lemmatised salient words, BM25 | Q R@10 0.67 vs 0.80 without lemmas | **No gain** |
| Per-section top-30 salient words | Q R@10 0.80 vs full BM25 0.97 | Weaker than a shared vocabulary |
| Corpus-wide vocabulary, N=2,000 | Q R@10 0.80, nnz 37 | Too small |
| Corpus-wide vocabulary, N=5,000 | Q R@10 0.97 (full BM25 0.97), nnz 96 vs 175 | **Works** |
| Corpus-wide vocabulary, N=10,000 | Q R@5 0.97 (full BM25 0.93), nnz 143 | Works, little extra |
| MMR vs plain top-relevance at the same N | within 3 points at N=5,000, tied at N=10,000 | **MMR dispersion not shown to help** |
| End to end: RRF(vocab-5000 BM25, summary embedding) vs RRF(full BM25, original embedding) | Q R@10 0.90 vs 0.93; H R@10 0.65 vs 0.65 | **Ties within noise (one question = 3.3 points)** |
| Lexical payload for the 200 papers | 3.15 MB vs 14.72 MB (ratio 0.214); SQL equals numpy BM25 | **Measured** |
| Adjacency rerank over the sparse top 50, whole words (alpha 1.0) | Q R@1 0.80 to 0.87, R@10 0.97 unchanged; H R@1 0.20 to 0.25, R@10 0.50 to 0.55 | Small lift; questions inflate it (their word pairs occur in the answer by construction) |
| Adjacency rerank with atto-1000 tokens instead of words | Q R@1 0.77, H R@1 0.15 to 0.20 | No gain over words |
| Corpus-trained capped BPE (survivors 3 <= df <= N/2, vocab = n_terms x sigma) vs whole words, BM25 as inner product (`eval_bpe_sigma.py`) | sigma 1, full-corpus tokenizer: Q R@1/R@10 0.83/0.97, H R@10 0.65, 188 nnz (1,517 B/row); whole-word top-5,000: 0.77/0.97, 0.60, 98 nnz (803 B/row); 25% sample tokenizer: 0.83/0.97, 0.60; 10%: 0.80/0.97, 0.50; 0 unknown tokens; sigma 0.5, 1, 2 not separable; dropping pieces with df > N/2 cuts nnz about 10%, recall unchanged | **Ties whole-word BM25; about 1.7x the bytes of whole-word top-5,000; tokenizer sample of 25% holds.** idf was taken from the full corpus. Typo battery (one swap per variant): BPE sigma 1 Q R@10 0.97, H R@10 0.45; whole-word top-5,000 0.94 / 0.41; whole-word full 0.97 / 0.52; no clear typo advantage for BPE |
| Scaling: freeze the build on half the papers (`eval_drift.py`), query sections of the unseen half (16 questions, 9 headings) | B-gold Q R@1/R@10, H R@10: whole-word built on all papers 0.75/0.94, 0.67; whole-word top-5,000 frozen on half 0.62/0.88, 0.44 (represents 68% of query words); every df>=2 term 0.69/0.94, 0.56 (93%); capped BPE frozen on half 0.81/0.94, 0.67 (100%, 0 unknown tokens); BPE with idf and avgdl from the half only 0.69/0.94, 0.67 | **Capped BPE keeps full-corpus R@10 on unseen papers and needs no corpus-wide pass; a frozen whole-word vocabulary loses it.** Cost 1,572 vs 960 bytes per row. Counting time was not measured; n is tiny, one split |
| RRF with the nomic dense channel vs sparsevec alone (768, 512, 256 d, w 0.25 to 1.0) | H R@1 +.05, R@10 up to +.15; P R@1 +.07 to +.10; Q R@1 -.03 to -.17 | One to three items; sizes not separable |
| Encoders for the dense channel | nomic 256 best (Q hybrid R@10 0.93); MiniLM 0.90; gemma 256 / 128 / 64 0.83 / 0.87 / 0.77; static m2v 0.87 hybrid but dense alone 0.23 to 0.50 | Static fails; 64 d too small |

## 6. Applicability envelope

**Works well when:**
- the corpus is Markdown with headings the author chose, so sections are meaningful units;
- files stay on disk and a service on the same machine can read them quickly (whole-paper split about 50 ms p95);
- queries share vocabulary with the text (questions and headings in the pilot).

**Fails or degrades when:**
- a contextual dense encoder is not available (a static encoder wrecks fusion);
- the corpus changes vocabulary fast: the vocabulary, idf and avgdl are frozen, new terms are dropped until a rebuild (unmeasured loss);
- files are edited in place: pointers and hashes go stale (flagged, not repaired);
- queries use only words outside the vocabulary (the share of query terms inside the 5,000-term vocabulary was 46%; recall still held in the pilot).

**Environment assumptions:** PostgreSQL with pgvector 0.8.1, Python with scikit-learn, scipy, numpy, LangChain text splitters, an ollama server for the encoder.

## 7. NOT TESTED (open work, in priority order)

1. Corpus-trained capped BPE vs whole words under real or multiple typos. One adjacent-letter swap per query did not show the expected sub-word advantage (variants of one query are correlated, so n is about 50 queries, not 146). Also the BPE's idf from a sampled df (the pilot used full-corpus idf), and the pretrained atto tokenizers (250 and 1,000 tokens) never tested at a sigma-sized vocabulary.
2. A dense channel that matters: a paraphrase set that really drops the section's words (the pilot's set kept 66% of them), and a stronger question writer than a 2B model.
3. Real user questions. The 30 questions were written by a 2B model from the gold section's own text, which favours lexical overlap.
4. Scale beyond 200 papers (the drift test used a half split of 4,003 sections; the cost of the counting pass the BPE avoids was never timed, only its recall effect).
5. The 0.5 summary ratio and the sqrt-length score normalisation (only matter if the dense channel is on).
6. Query rephrasing (five rephrasings averaged) has no measured benefit yet.
7. The `mmr-dst` salient/differentiating lanes as written (per-document, BM25 + Postgres lexemes); the pilot used a corpus-wide MMR over a term list instead.
8. Pointer behaviour when a heading is inserted (section numbers shift; the hash catches it, repair is a whole-paper re-ingest).

## 8. CLOSED (do not re-test without new data)

- The FIXED pretrained atto vocabularies (250 and 1,000 tokens) as the sparse term identity, atto 1-3 grams, and lemmatised salient words (section 5 numbers). Scope: this does not close a corpus-trained capped BPE sized by surviving words, which ties whole-word BM25.
- model2vec as the dense channel for short queries.
- Per-section top-K salient words as the sparse representation.
- MMR dispersion in vocabulary selection: not shown to help at V = 5,000 or 10,000 on 200 papers (context recorded; re-test when the corpus or V changes).
- 64-d embeddings (dense R@10 0.60 on questions against 0.73 at 128 d).
- Storing a sha256, byte offsets or a file path per row (operator decision; 8-byte hash and a recomputed split replace them).
