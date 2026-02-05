# Core-Compare: UI Wireframe and Stack Notes

## Dual-Pane Interface (System A vs System B)

```
+----------------------------------------------------------------------------------+
| Core-Compare                                                                     |
| [Scenario Switcher: Gaming | Video Editing | Coding]                            |
+----------------------------------------------------------------------------------+
| System A (Left Pane)                     | System B (Right Pane)                |
|------------------------------------------|---------------------------------------|
| [Hardware Picker]                         | [Hardware Picker]                    |
| - Device Type (Mac/PC)                    | - Device Type (Mac/PC)               |
| - CPU Dropdown                            | - CPU Dropdown                       |
| - GPU Dropdown                            | - GPU Dropdown                       |
| - Memory Bandwidth Slider                 | - Memory Bandwidth Slider            |
| - Form Factor (Desktop/Laptop)            | - Form Factor (Desktop/Laptop)       |
|------------------------------------------|---------------------------------------|
| [Key Metrics Cards]                       | [Key Metrics Cards]                  |
| - FPS @ 1080p/1440p/4K                    | - FPS @ 1080p/1440p/4K               |
| - 4K Render Time (10 min clip)            | - 4K Render Time (10 min clip)       |
| - Coding Responsiveness Score             | - Coding Responsiveness Score        |
|------------------------------------------|---------------------------------------|
| [Radar Chart]                             | [Radar Chart]                        |
| Single-core • Multi-core • GPU Power      | Single-core • Multi-core • GPU Power |
| Memory Latency • Power Efficiency         | Memory Latency • Power Efficiency    |
+----------------------------------------------------------------------------------+
| Comparison Summary (Delta highlights, bottleneck warnings, tips)                 |
+----------------------------------------------------------------------------------+
```

## Scenario Switcher Behavior
- **Gaming**: Emphasizes FPS breakdown, GPU power, and bottleneck warnings.
- **Video Editing**: Emphasizes render time and memory bandwidth.
- **Coding**: Emphasizes single-core speed, efficiency, and thermal headroom.

## Radar Chart Metrics
1. Single-core Speed
2. Multi-core Speed
3. GPU Power
4. Memory Latency (lower latency = higher score)
5. Power Efficiency

## Technical Stack Recommendation
- **Frontend**: Next.js + TypeScript + Tailwind CSS.
  - Charts: Recharts or Radar chart support via Nivo or Chart.js.
- **Backend**: FastAPI for the performance logic engine.
  - Python module hosts `calculatePerformance()` and data adapters.
- **Data Layer**: JSON seed data + optional SQLite/PostgreSQL for caching.
  - Background jobs to refresh benchmark data.
- **Deployment**: Vercel for frontend, Fly.io or Render for FastAPI.

## Real-Time Data Ingestion (Sources)
- **Geekbench Browser**: Single-core and multi-core CPU scores for Mac/PC.
- **TechPowerUp GPU Database**: TFLOPS, VRAM, architecture notes.
- **3DMark Results**: Baseline gaming performance references.

## API Data Flow
1. Scheduled job pulls data from the sources above (respecting usage policies).
2. Normalizes scores into the JSON schema.
3. Caches normalized scores for fast UI comparison.
