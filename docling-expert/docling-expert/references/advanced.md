# Advanced Docling Reference

## Table of Contents

1. [PDF Pipeline Options (Full)](#pdf-pipeline-options)
2. [Layout Model Variants](#layout-model-variants)
3. [OCR Engine Details](#ocr-engine-details)
4. [VLM Model Specs](#vlm-model-specs)
5. [ASR Model Specs](#asr-model-specs)
6. [Backend Options](#backend-options)
7. [Threaded Pipeline](#threaded-pipeline)
8. [Document Extractor (Experimental)](#document-extractor)
9. [LangChain Integration](#langchain-integration)
10. [LlamaIndex Integration](#llamaindex-integration)
11. [Architecture Internals](#architecture-internals)

---

## PDF Pipeline Options

Full `PdfPipelineOptions` configuration:

```python
from docling.datamodel.pipeline_options import PdfPipelineOptions

options = PdfPipelineOptions(
    # Table processing
    do_table_structure=True,
    table_structure_options=TableStructureOptions(
        do_cell_matching=True,
        mode=TableFormerMode.ACCURATE,
    ),

    # OCR
    do_ocr=True,
    ocr_options=OcrAutoOptions(),

    # Layout
    layout_options=LayoutOptions(
        create_orphan_clusters=True,
        skip_cell_assignment=False,
    ),

    # Code & formula enrichment
    do_code_enrichment=False,
    do_formula_enrichment=False,

    # Image handling
    generate_page_images=False,
    generate_picture_images=False,
    images_scale=1.0,

    # Picture classification & description
    do_picture_classification=False,
    do_picture_description=False,

    # Chart extraction
    do_chart_extraction=False,

    # Timeouts
    document_timeout=None,  # seconds, None = no timeout

    # Hardware
    accelerator_options=AcceleratorOptions(
        device=AcceleratorDevice.AUTO,
        num_threads=4,
    ),
)
```

---

## Layout Model Variants

Available layout model configurations (from `docling.datamodel.layout_model_specs`):

| Model | Identifier | Notes |
|-------|-----------|-------|
| Heron (default) | `DOCLING_LAYOUT_HERON` | Balanced speed/accuracy |
| Heron 101 | `DOCLING_LAYOUT_HERON_101` | Variant |
| Egret Medium | `DOCLING_LAYOUT_EGRET_MEDIUM` | Medium accuracy |
| Egret Large | `DOCLING_LAYOUT_EGRET_LARGE` | High accuracy |
| Egret XLarge | `DOCLING_LAYOUT_EGRET_XLARGE` | Highest accuracy |
| Layout V2 | `DOCLING_LAYOUT_V2` | Legacy |

```python
from docling.datamodel.pipeline_options import LayoutOptions
from docling.datamodel.layout_model_specs import DOCLING_LAYOUT_EGRET_LARGE

options = PdfPipelineOptions()
options.layout_options = LayoutOptions(model_spec=DOCLING_LAYOUT_EGRET_LARGE)
```

---

## OCR Engine Details

### EasyOcrOptions
```python
EasyOcrOptions(
    lang=["en", "fr", "de", "es"],  # Language codes
    use_gpu=True,                    # Auto-detected
    confidence_threshold=0.5,
    model_storage_directory=None,    # Custom model path
)
```

### TesseractOcrOptions (Python bindings)
```python
TesseractOcrOptions(
    lang=["eng", "fra", "deu"],  # Tesseract language codes
    psm=3,                       # Page segmentation mode (0-13)
    path=None,                   # Custom tessdata path
)
```

### TesseractCliOcrOptions (CLI)
```python
TesseractCliOcrOptions(
    lang=["eng", "fra"],
    psm=3,
    tessdata_dir=None,
)
```

### RapidOcrOptions
```python
RapidOcrOptions(
    text_score=0.5,
    use_det=True,
    use_cls=True,
    use_rec=True,
    det_model_path=None,  # Custom detection model
    cls_model_path=None,  # Custom classification model
    rec_model_path=None,  # Custom recognition model
)
```

### OcrMacOptions (macOS only)
```python
OcrMacOptions(
    recognition_level="accurate",  # or "fast"
    lang=["en-US", "fr-FR"],       # Locale-based codes
)
```

---

## VLM Model Specs

### Available Presets

| Preset Name | Model | Engine Support |
|-------------|-------|----------------|
| `granite_docling` | `ibm-granite/granite-docling-258M` | Transformers, MLX, vLLM, API |
| `smoldocling` | `docling-project/SmolDocling-256M-preview` | Transformers, MLX, vLLM |
| `pixtral` | `mistral-community/pixtral-12b` | Transformers, MLX |
| `got_ocr` | `stepfun-ai/GOT-OCR-2.0-hf` | Transformers |
| `phi4` | `microsoft/Phi-4-multimodal-instruct` | Transformers |
| `qwen25vl` | `mlx-community/Qwen2.5-VL-3B-Instruct-bf16` | MLX |
| `gemma3_12b` | `mlx-community/gemma-3-12b-it-bf16` | MLX |
| `gemma3_27b` | `mlx-community/gemma-3-27b-it-bf16` | MLX |
| `dolphin` | `ByteDance/Dolphin` | Transformers |

### Engine Options

```python
# HuggingFace Transformers (default)
from docling.datamodel.pipeline_options import TransformersVlmEngineOptions
engine = TransformersVlmEngineOptions()

# Apple MLX
from docling.datamodel.pipeline_options import MlxVlmEngineOptions
engine = MlxVlmEngineOptions()

# API-based (vLLM, Ollama, KServe)
from docling.datamodel.pipeline_options import ApiVlmEngineOptions
engine = ApiVlmEngineOptions(
    url="http://localhost:8000/v1/chat/completions",
    concurrency=64,
    api_key=None,     # Optional
    timeout=120,
)
```

### Response Formats
- `DOCTAGS` - Docling's semantic XML format (default for granite_docling)
- `MARKDOWN` - Standard markdown output
- `PLAINTEXT` - Plain text
- `DEEPSEEKOCR_MARKDOWN` - DeepSeek-specific format

---

## ASR Model Specs

### Auto-selecting Models (picks MLX on Apple Silicon, native otherwise)

| Constant | Size |
|----------|------|
| `asr_model_specs.WHISPER_TINY` | ~39M params |
| `asr_model_specs.WHISPER_BASE` | ~74M params |
| `asr_model_specs.WHISPER_SMALL` | ~244M params |
| `asr_model_specs.WHISPER_MEDIUM` | ~769M params |
| `asr_model_specs.WHISPER_LARGE` | ~1.5B params |
| `asr_model_specs.WHISPER_TURBO` | Latest OpenAI |

### Explicit Framework Models

Append `_MLX` for Apple Silicon (e.g., `WHISPER_TURBO_MLX`).
Append `_NATIVE` for CPU/CUDA (e.g., `WHISPER_TURBO_NATIVE`).

### ASR Options

```python
# Native Whisper options
InlineAsrNativeWhisperOptions(
    verbose=True,
    timestamps=True,
    word_timestamps=True,
    temperature=0.0,
    max_new_tokens=256,
    max_time_chunk=30.0,
)

# MLX Whisper options
InlineAsrMlxWhisperOptions(
    language="en",
    task="transcribe",  # or "translate"
    word_timestamps=True,
    no_speech_threshold=0.6,
)
```

---

## Backend Options

### PdfBackendOptions
```python
PdfBackendOptions(password="secret")  # Password-protected PDFs
```

### HTMLBackendOptions
```python
HTMLBackendOptions(
    fetch_images=False,      # Download referenced images
    source_uri=None,         # Base URI for relative paths
    add_title=True,          # Extract <title> as heading
    infer_furniture=True,    # Detect headers/footers
)
```

### MarkdownBackendOptions
```python
MarkdownBackendOptions(
    fetch_images=False,
    source_uri=None,
)
```

### MsExcelBackendOptions
```python
MsExcelBackendOptions(
    treat_singleton_as_text=False,  # Single-cell sheets as text
    gap_tolerance=0,                # Cell cluster merging tolerance
)
```

### XBRLBackendOptions
```python
XBRLBackendOptions(
    taxonomy=None,  # Path to custom XBRL taxonomy
)
```

---

## Threaded Pipeline

For high-throughput batch processing:

```python
from docling.pipeline.threaded_standard_pdf_pipeline import ThreadedStandardPdfPipeline
from docling.datamodel.pipeline_options import ThreadedPdfPipelineOptions

options = ThreadedPdfPipelineOptions()
options.ocr_batch_size = 4
options.layout_batch_size = 64
options.table_batch_size = 4
options.batch_polling_interval_seconds = 0.5
options.queue_max_size = 100

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=ThreadedStandardPdfPipeline,
            pipeline_options=options,
        )
    }
)
```

---

## Document Extractor (Experimental)

Structured data extraction using VLMs:

```python
from docling.document_extractor import DocumentExtractor

extractor = DocumentExtractor()
result = extractor.extract(source="invoice.pdf", template=MySchema)
```

This is a beta feature for extracting structured data from documents.

---

## LangChain Integration

```python
from langchain_docling import DoclingLoader
from langchain_docling.loader import ExportType
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Load and chunk documents
loader = DoclingLoader(
    file_path="document.pdf",
    export_type=ExportType.DOC_CHUNKS,
    chunker=HybridChunker(tokenizer=EMBED_MODEL),
)
docs = loader.load()

# Each doc has metadata with dl_meta (provenance, headings, bounding boxes)
for doc in docs:
    print(doc.page_content)
    print(doc.metadata["dl_meta"])
```

Requires: `pip install langchain-docling langchain-huggingface`

---

## LlamaIndex Integration

```python
from llama_index.readers.docling import DoclingReader

reader = DoclingReader()
documents = reader.load_data("document.pdf")
```

Requires: `pip install llama-index-readers-docling`

---

## Architecture Internals

### Processing Flow

```
DocumentConverter.convert(source)
  → Detect InputFormat
  → Select FormatOption (backend + pipeline)
  → Backend parses raw document
  → Pipeline orchestrates processing:
      _build_document()    → Parse structure
      _assemble_document() → Build DoclingDocument
      _enrich_document()   → Run ML enrichments (OCR, tables, layout)
  → Return ConversionResult
```

### Pipeline Types

| Pipeline | Use Case |
|----------|----------|
| `SimplePipeline` | Non-PDF formats (DOCX, HTML, etc.) |
| `StandardPdfPipeline` | PDF with layout analysis, OCR, tables |
| `ThreadedStandardPdfPipeline` | High-throughput PDF processing |
| `VlmPipeline` | Vision-Language Model conversion |
| `AsrPipeline` | Audio transcription |
| `ExtractionVlmPipeline` | Structured data extraction |

### Factory Pattern

Models are instantiated via factories that use pluggy for plugin registration:
- `OcrFactory` - OCR engine selection
- `LayoutFactory` - Layout model selection
- `TableStructureFactory` - Table model selection

Custom engines can be registered via setuptools entry points under the `docling` group.

### Settings

`AppSettings` from `docling.datamodel.settings` uses pydantic-settings with:
- Env prefix: `DOCLING_`
- Nested delimiter: `_` (max split: 1)
- Example: `DOCLING_PERF_PAGE_BATCH_SIZE=8`

Key settings groups:
- `perf` - Batch sizes, concurrency
- `debug` - Visualization flags, profiling
- `inference` - Torch compilation settings
- `cache_dir` - Model cache (default: `~/.cache/docling`)
- `artifacts_path` - Pre-downloaded model artifacts
