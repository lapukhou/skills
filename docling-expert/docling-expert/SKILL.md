---
name: docling-expert
description: >
  Expert guidance for writing code with the Docling document processing library.
  Use this skill whenever the user wants to convert, parse, or extract content from
  documents (PDF, DOCX, PPTX, XLSX, HTML, images, audio, LaTeX, CSV, XML, Markdown)
  using Docling. Trigger on: imports from `docling`, mentions of DocumentConverter,
  DoclingDocument, document conversion pipelines, OCR configuration, VLM pipelines,
  ASR pipelines, or any reference to the docling library. Also trigger when users
  ask about extracting tables from PDFs, converting documents to markdown, chunking
  documents for RAG, or setting up document processing pipelines.
---

# Docling Expert

Docling converts documents (PDF, DOCX, PPTX, XLSX, HTML, images, audio, and more) into a unified `DoclingDocument` representation. This skill helps you write correct, idiomatic Docling code.

## Quick Reference

### Minimal Conversion

```python
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("document.pdf")
print(result.document.export_to_markdown())
```

### Key Imports

```python
# Core
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat

# Pipeline options
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableStructureOptions

# OCR engines
from docling.datamodel.pipeline_options import (
    EasyOcrOptions,
    TesseractOcrOptions,
    TesseractCliOcrOptions,
    RapidOcrOptions,
    OcrMacOptions,
    OcrAutoOptions,
)

# VLM pipeline
from docling.pipeline.vlm_pipeline import VlmPipeline
from docling.datamodel.pipeline_options import VlmPipelineOptions, VlmConvertOptions

# ASR pipeline
from docling.pipeline.asr_pipeline import AsrPipeline
from docling.datamodel.pipeline_options import AsrPipelineOptions
from docling.datamodel import asr_model_specs

# Chunking (from docling-core)
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.transforms.chunker.hierarchical_chunker import HierarchicalChunker

# Accelerator
from docling.datamodel.pipeline_options import AcceleratorOptions, AcceleratorDevice
```

## Supported Input Formats

Use `InputFormat` enum: `PDF`, `DOCX`, `PPTX`, `XLSX`, `CSV`, `HTML`, `IMAGE`, `AUDIO`, `MD`, `ASCIIDOC`, `LATEX`, `XML_JATS`, `XML_USPTO`, `XML_XBRL`, `METS_GBS`, `JSON_DOCLING`, `VTT`.

## Configuring PDF Conversion

```python
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    TableStructureOptions,
    TableFormerMode,
)

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True
pipeline_options.table_structure_options = TableStructureOptions(
    do_cell_matching=True,
    mode=TableFormerMode.ACCURATE,  # or FAST
)
pipeline_options.generate_page_images = False
pipeline_options.generate_picture_images = False
pipeline_options.images_scale = 1.0  # 1.0 = 72 DPI

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
    }
)
```

### OCR Engine Selection

```python
# Auto-select best available engine (default)
pipeline_options.ocr_options = OcrAutoOptions()

# EasyOCR (80+ languages, GPU support)
pipeline_options.ocr_options = EasyOcrOptions(lang=["en", "fr", "de"])

# RapidOCR (fast, lightweight)
pipeline_options.ocr_options = RapidOcrOptions()

# Tesseract (Python bindings)
pipeline_options.ocr_options = TesseractOcrOptions()

# macOS native OCR
pipeline_options.ocr_options = OcrMacOptions(recognition_level="accurate")
```

### Image & Picture Extraction

```python
from docling_core.types.doc import PictureItem

pipeline_options.generate_picture_images = True
pipeline_options.images_scale = 2.0  # Higher DPI for quality

result = converter.convert(source)
for item, level in result.document.iterate_items():
    if isinstance(item, PictureItem):
        image = item.get_image(result.document)
        image.save(f"figure_{item.label}.png")
```

### Table Extraction

```python
result = converter.convert("document.pdf")
for table in result.document.tables:
    df = table.export_to_dataframe(doc=result.document)
    html = table.export_to_html(doc=result.document)
```

## VLM Pipeline (Vision-Language Model)

Use presets to configure VLM-based conversion. This processes documents using a vision model instead of traditional layout analysis.

```python
from docling.pipeline.vlm_pipeline import VlmPipeline
from docling.datamodel.pipeline_options import VlmPipelineOptions, VlmConvertOptions

# Use a preset (recommended)
vlm_options = VlmConvertOptions.from_preset("granite_docling")

# Available presets: "granite_docling", "smoldocling", "pixtral",
# "got_ocr", "phi4", "qwen25vl", "gemma3_12b", "gemma3_27b", "dolphin"

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=VlmPipelineOptions(vlm_options=vlm_options),
        ),
        InputFormat.IMAGE: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=VlmPipelineOptions(vlm_options=vlm_options),
        ),
    }
)
```

### VLM with Specific Engine

```python
# MLX on Apple Silicon
from docling.datamodel.pipeline_options import MlxVlmEngineOptions
vlm_options = VlmConvertOptions.from_preset(
    "granite_docling",
    engine_options=MlxVlmEngineOptions(),
)

# API server (vLLM, Ollama, etc.)
from docling.datamodel.pipeline_options import ApiVlmEngineOptions
vlm_options = VlmConvertOptions.from_preset(
    "granite_docling",
    engine_options=ApiVlmEngineOptions(
        url="http://localhost:8000/v1/chat/completions",
        concurrency=64,
    ),
)
```

## ASR Pipeline (Audio/Speech)

```python
from docling.pipeline.asr_pipeline import AsrPipeline
from docling.datamodel.pipeline_options import AsrPipelineOptions
from docling.datamodel import asr_model_specs
from docling.document_converter import DocumentConverter, AudioFormatOption

pipeline_options = AsrPipelineOptions()
pipeline_options.asr_options = asr_model_specs.WHISPER_TURBO
# Models: WHISPER_TINY, WHISPER_SMALL, WHISPER_BASE, WHISPER_MEDIUM,
#          WHISPER_LARGE, WHISPER_TURBO
# MLX variants: WHISPER_TINY_MLX, ..., WHISPER_TURBO_MLX

converter = DocumentConverter(
    format_options={
        InputFormat.AUDIO: AudioFormatOption(
            pipeline_cls=AsrPipeline,
            pipeline_options=pipeline_options,
        ),
    }
)
result = converter.convert("recording.mp3")
```

## Export Formats

```python
result = converter.convert(source)
doc = result.document

# Markdown
md = doc.export_to_markdown()
doc.save_as_markdown("output.md")

# Plain text (no formatting)
txt = doc.export_to_markdown(strict_text=True)

# HTML (with embedded images)
from docling_core.types.doc import ImageRefMode
doc.save_as_html("output.html", image_mode=ImageRefMode.EMBEDDED)

# JSON
doc.save_as_json("output.json")

# DocTags (semantic XML format)
doctags = doc.export_to_doctags()
doc.save_as_doctags("output.doctags")
```

## Batch Conversion

```python
from docling.datamodel.base_models import ConversionStatus

sources = ["doc1.pdf", "doc2.docx", "doc3.html"]
results = converter.convert_all(sources, raises_on_error=False)

for result in results:
    if result.status == ConversionStatus.SUCCESS:
        print(result.document.export_to_markdown())
    elif result.status == ConversionStatus.PARTIAL_SUCCESS:
        print(f"Partial: {[e.error_message for e in result.errors]}")
    else:
        print(f"Failed: {result.input.file}")
```

## Chunking for RAG

```python
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker

converter = DocumentConverter()
result = converter.convert("document.pdf")

chunker = HybridChunker(tokenizer="sentence-transformers/all-MiniLM-L6-v2")
chunks = list(chunker.chunk(result.document))

for chunk in chunks:
    print(chunk.text)
    print(chunk.meta)  # Contains headings, page numbers, bounding boxes
```

## GPU Acceleration

```python
from docling.datamodel.pipeline_options import AcceleratorOptions, AcceleratorDevice

pipeline_options = PdfPipelineOptions()
pipeline_options.accelerator_options = AcceleratorOptions(
    device=AcceleratorDevice.CUDA,  # AUTO, CPU, CUDA, MPS
    num_threads=4,
)
```

## Error Handling

Always check `ConversionStatus` before accessing the document:

```python
from docling.datamodel.base_models import ConversionStatus

result = converter.convert(source)
if result.status == ConversionStatus.FAILURE:
    for error in result.errors:
        print(f"{error.component_type}: {error.error_message}")
    return

# Safe to use result.document here
```

## Backend Options

```python
from docling.datamodel.backend_options import PdfBackendOptions, HTMLBackendOptions

# Password-protected PDF
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            backend_options=PdfBackendOptions(password="secret"),
        ),
    }
)

# HTML with image fetching
from docling.document_converter import FormatOption
from docling.backend.html_backend import HTMLDocumentBackend
from docling.pipeline.simple_pipeline import SimplePipeline

converter = DocumentConverter(
    format_options={
        InputFormat.HTML: FormatOption(
            pipeline_cls=SimplePipeline,
            backend=HTMLDocumentBackend,
            backend_options=HTMLBackendOptions(fetch_images=True),
        ),
    }
)
```

## Environment Variables

All settings use `DOCLING_` prefix with `_` as nested delimiter:
- `DOCLING_PERF_PAGE_BATCH_SIZE` - Pages per batch
- `DOCLING_DEBUG_VISUALIZE_LAYOUT` - Debug layout visualization
- `DOCLING_ARTIFACTS_PATH` - Model cache location
- `DOCLING_CACHE_DIR` - General cache directory

## Common Pitfalls

1. **Forgetting to enable image generation** - Set `generate_picture_images=True` before trying to extract images.
2. **Not checking ConversionStatus** - Always check `result.status` before accessing `result.document`. Partial failures are common with complex documents.
3. **OCR engine not installed** - EasyOCR and Tesseract require separate installation. Use `OcrAutoOptions()` to auto-select.
4. **VLM preset names** - Use exact preset name strings like `"granite_docling"`, not model repo IDs.
5. **Missing system dependencies** - Tesseract needs `tesseract-ocr` system package. Audio needs FFmpeg. Some Office formats need LibreOffice.

## Advanced Reference

For detailed information on all pipeline options, VLM model specs, ASR configurations, layout model variants, factory patterns, and integration patterns (LangChain, LlamaIndex), read `references/advanced.md` in this skill directory.
