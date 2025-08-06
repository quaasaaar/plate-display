# Plate Display Manager

A Python library for real-time visualization of microplate processing with a terminal-based interface using Rich.

## Features

- **Real-time plate visualization**: Live display of plate status with customizable grid layouts
- **Field of view tracking**: Track current processing position with FOV indicators
- **Well property monitoring**: Display and update well-specific properties in real-time
- **Color-coded status**: Visual indicators for different well states
- **Configurable layouts**: Support for various plate formats (96, 384, 1536-well plates)
- **High refresh rates**: Smooth updates with configurable refresh frequency

## Installation

```bash
pip install plate-display
```

Or for development:

```bash
git clone <repository-url>
cd plate_display
pip install -e .
```

## Quick Start

```python
from plate_display import PlateLiveDisplay
import time

# Create a display for a 96-well plate
with PlateLiveDisplay("MyPlate", rows="ABCDEFGH", cols=range(1, 13)) as display:
    # Mark wells as processed
    display.mark_well("A1", "✅")
    display.mark_well("A2", "X")
    
    # Track field of view processing
    display.mark_fov("B1", 5)  # Currently processing FOV 5
    
    # Update well properties
    display.update_well_properties("A1", {
        "cell_count": 150,
        "viability": 0.95,
        "confluence": 0.8
    })
    
    time.sleep(2)  # Keep display active
```

## API Reference

### PlateLiveDisplay

Main class for creating and managing the live plate display.

#### Constructor

```python
PlateLiveDisplay(
    plate_name: str,
    rows: str = "ABCDEFGHIJKLMNOP",
    cols: range = range(1, 25),
    refresh_per_second: int = 10,
    max_properties_display: int = 10
)
```

**Parameters:**
- `plate_name`: Name of the plate to display in the header
- `rows`: String of row labels (default: A-P for 384-well plate)
- `cols`: Range or list of column numbers (default: 1-24 for 384-well plate)
- `refresh_per_second`: Display refresh rate (default: 10 Hz)
- `max_properties_display`: Maximum number of wells to show in properties panel

#### Methods

##### `mark_well(well: str, status: str = "X")`
Mark a well with a specific status indicator.

**Parameters:**
- `well`: Well identifier (e.g., "A1", "B12")
- `status`: Status character/string to display

**Status Colors:**
- `"X"`: Green (completed)
- `"!"`: Red (error/warning)
- `"."`: Dim (empty/unprocessed)
- `"F{n}"`: Yellow (field of view n)

##### `mark_fov(well: str, fov_index: int)`
Mark a well with its current field of view being processed.

**Parameters:**
- `well`: Well identifier
- `fov_index`: Current field of view number

##### `update_well_properties(well: str, properties: dict)`
Update properties for a specific well.

**Parameters:**
- `well`: Well identifier
- `properties`: Dictionary of property names and values

## Usage Examples

### Basic 96-Well Plate

```python
from plate_display import PlateLiveDisplay
import random
import time

# 96-well plate configuration
with PlateLiveDisplay("96-Well Assay", rows="ABCDEFGH", cols=range(1, 13)) as display:
    for row in "ABCDEFGH":
        for col in range(1, 13):
            well = f"{row}{col}"
            
            # Simulate processing multiple FOVs
            for fov in range(1, 6):
                display.mark_fov(well, fov)
                time.sleep(0.1)
            
            # Mark as completed and add properties
            display.mark_well(well, "✅")
            display.update_well_properties(well, {
                "cell_count": random.randint(50, 200),
                "viability": round(random.uniform(0.7, 0.99), 2),
                "area": round(random.uniform(100, 500), 1)
            })
            
            time.sleep(0.2)
```

### High-Throughput Processing

```python
from plate_display import PlateLiveDisplay
import concurrent.futures
import time

def process_well(display, well):
    """Simulate well processing with multiple FOVs"""
    for fov in range(1, 10):
        display.mark_fov(well, fov)
        time.sleep(0.05)  # Simulate imaging time
    
    display.mark_well(well, "✅")
    display.update_well_properties(well, {
        "processing_time": round(time.time() % 100, 2),
        "quality_score": round(random.uniform(0.8, 1.0), 3)
    })

# 384-well plate with concurrent processing
with PlateLiveDisplay("HTS-384", refresh_per_second=30) as display:
    wells = [f"{r}{c}" for r in "ABCDEFGHIJKLMNOP" for c in range(1, 25)]
    
    # Process wells concurrently (demo - adjust thread count as needed)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(process_well, display, well) for well in wells[:96]]
        concurrent.futures.wait(futures)
```

### Error Handling and Status Indicators

```python
from plate_display import PlateLiveDisplay
import random

with PlateLiveDisplay("Quality Control", rows="ABCDEFGH", cols=range(1, 13)) as display:
    for row in "ABCDEFGH":
        for col in range(1, 13):
            well = f"{row}{col}"
            
            # Simulate different outcomes
            outcome = random.choice(["success", "warning", "error"])
            
            if outcome == "success":
                display.mark_well(well, "✅")
                display.update_well_properties(well, {"status": "OK", "qc_pass": True})
            elif outcome == "warning":
                display.mark_well(well, "⚠️")
                display.update_well_properties(well, {"status": "Warning", "qc_pass": True})
            else:
                display.mark_well(well, "!")
                display.update_well_properties(well, {"status": "Failed", "qc_pass": False})
```

## Plate Format Configurations

### Common Plate Formats

```python
# 6-well plate
PlateLiveDisplay("6-well", rows="AB", cols=range(1, 4))

# 12-well plate
PlateLiveDisplay("12-well", rows="ABC", cols=range(1, 5))

# 24-well plate
PlateLiveDisplay("24-well", rows="ABCD", cols=range(1, 7))

# 48-well plate
PlateLiveDisplay("48-well", rows="ABCDEF", cols=range(1, 9))

# 96-well plate
PlateLiveDisplay("96-well", rows="ABCDEFGH", cols=range(1, 13))

# 384-well plate (default)
PlateLiveDisplay("384-well", rows="ABCDEFGHIJKLMNOP", cols=range(1, 25))

# 1536-well plate
PlateLiveDisplay("1536-well", rows="ABCDEFGHIJKLMNOPQRSTUVWXYZ", cols=range(1, 49))
```

## Performance Tips

- Use higher `refresh_per_second` values (20-60) for smooth real-time updates
- Limit `max_properties_display` for better performance with large datasets
- Use context manager (`with` statement) for proper resource cleanup
- Consider batching property updates for high-throughput scenarios

## Dependencies

- `rich` - Terminal rendering and formatting
- Python 3.12+

## License

This project is licensed under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

Quentin Leprat (quaasaaar@users.noreply.github.com)