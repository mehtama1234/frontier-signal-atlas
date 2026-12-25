# Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `waiting_or_movement`

## Provenance

- **Trend ID**: `trend:paged-kv-and-sparse-long-context-serving`
- **Theme**: `efficient_ai_systems_and_hardware_codesign`
- **Primary Anchor Source**: `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/long-context-sparse-attention-lserve.json` (`sha256: c05ddee7d5215fc0...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Long-context systems studies in MIT 6.5940 show that score-to-probability normalization attention dumps unused probability mass onto opening sink word pieces (StreamingLLM) and separates into a small set of retrieval heads plus many local streaming heads (DuoAttention).
- **Industrial Lab Signal**: Labs pair PagedAttention block tables and prefix sharing with hierarchical sparse KV paging (LServe) to cut both prefill and decode memory traffic across 100k+ word piece windows.
- **Industry Deployment Signal**: Production LLM engines rely on paged KV blocks and continuous iteration-level batching to eliminate 60%+ memory fragmentation, while sparse head-level KV eviction is beginning to enter long-context agent serving.
- **Gap Diagnosis**: Paging eliminates wasted empty slots, but truly million-word piece agent traces still outgrow single-GPU high-bandwidth memory (HBM) unless retrieval and streaming heads are separated without hurting needle-in-a-haystack recall.

## 5-Rung Why-Ladder

1. **What changed**: Replacing contiguous max-length KV buffers and dense all-head attention with non-contiguous paged KV blocks, copy-on-write prefix sharing, attention-sink retention, and retrieval-vs-streaming head separation (DuoAttention / LServe).
2. **Why it helps**: Block paging removes internal fragmentation from unknown output lengths, while restricting non-retrieval heads to opening sink word pieces plus a recent window cuts KV bytes fetched per generated word piece.
3. **Why that matters** (`waiting_or_movement`): One-step-at-a-time decoding must haul the entire live saved prompt memory from high-bandwidth memory (HBM) for every single generated word piece, so memory capacity and bandwidth strictly cap concurrent users and speed.
4. **Simple picture**: Research team reading a 1,000-page binder: two archivists keep the full binder indexed in neat loose-leaf folders, while everyone else only holds the cover page and the last two pages.
5. **Disproof test**: If compressing streaming heads to sink-plus-window causes needle-in-a-haystack recall to collapse even when retrieval heads keep full KV history, then attention roles are not separable across heads.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `block`, `room`, `cover`, `recent`, `share`, `skip`

**Question & purpose**: How can serving systems handle book-length chats for many users without running out of GPU memory room?

**Plain answer**: Reserving one giant empty strip per chat wastes most of the chip memory room. Breaking stored notes into small blocks lets you fill gaps and share common starts across users. In long texts, most heads only need the opening cover and recent lines, so they can skip old pages.

**What flips the answer**: If every chat is short, fixed-length, and demands all heads to cross-reference every word piece, static buffers work without paging or skipping.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Storing files on a disk in scattered 4 KB pages tracked by a table while keeping only the table of contents and current chapter open on your desk.

**What the analogy does not preserve**: Disk pages are read sequentially by an OS, whereas GPU attention chip math steps gather scattered KV blocks in parallel and learn per-head retrieval vs streaming gates on calibration data.

**Transfer puzzle**: A coding agent serves 500 developers sharing a 10k-word piece repo header with variable replies, and HBM fills up at batch size 10. Later, a naive sliding window drops the opening word pieces and output turns to gibberish. Explain both failures and fixes.

- **Strong**: Applies PagedAttention + prefix block sharing to stop max-length fragmentation and duplicate header storage, and explains score-to-probability normalization attention sinks (keeping initial sink word pieces + recent window as in StreamingLLM/DuoAttention).
- **Partial**: Mentions prompt caching and keeping the system prompt, without explaining block paging or score-to-probability normalization attention sinks.
- **Misconception**: Assumes adding faster compute cores fixes the HBM capacity wall or blames sliding-window gibberish purely on positional encoding.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `PagedAttention & Prefix Sharing` | Storing growing notes in small scattered blocks and sharing identical opening blocks | Eliminates contiguous max-length fragmentation and duplicates across parallel prompts. |
| `Attention Sinks (StreamingLLM)` | Keeping opening cover words permanently so attention has a stable anchor | Absorbs excess score-to-probability normalization mass so infinite streaming stays numerically stable. |
| `DuoAttention & LServe` | Letting local heads skip old pages while search heads keep full indexed blocks | Combines retrieval/streaming head separation with hierarchical paging for unified long-context serving. |

**Course-Repo Anchors**:
- `mit-65940-efficient-ai-concepts-research` — `analysis/why-ladder/long-context-sparse-attention-lserve.json`: Pins MIT 6.5940 Lectures 13 and 15 on PagedAttention, StreamingLLM, DuoAttention, and LServe.

**Scope limits**: Anchored to MIT 6.5940 Fall 2026 Lectures 13 and 15 plus local KV paging simulation; exact retrieval-head fraction depends on model architecture and task.
