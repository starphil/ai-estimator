# Sky Data AI Platform PowerPoint Generator

Configurable PowerPoint generator that creates presentations from JSON configuration files.

## Features

✅ **Fully Configurable**
- Slide structure defined in JSON
- Component data in separate JSON file
- Styling and layout configuration
- Enable/disable individual slides

✅ **Flexible Layouts**
- Table slides with custom columns
- Architecture diagrams with sections
- Grid and vertical layouts
- Custom positioning

✅ **Styling Options**
- Color schemes (can be disabled)
- Font configurations
- Block sizes
- Borders and fills

## Installation

```bash
pip install python-pptx
Usage
Basic Usage
python generate_ppt.py
Custom Configuration
python generate_ppt.py --config my_config.json --data my_data.json --output my_presentation.pptx
Command Line Options
--config
: Configuration file path (default: config.json)
--data
: Data file path (default: components_data.json)
--output
: Output PowerPoint file (default: Sky_Data_AI_Platform.pptx)
Configuration Files
config.json
Main configuration file containing:

Presentation settings (title, size)
Styling options (colors, fonts)
Block sizes
Slide definitions
components_data.json
Data file containing:

Sky Data capabilities
AI platform components
Architecture layout structure
Customization
Adding a New Slide
Edit
config.json
and add to the
slides
array:

{
  "slide_number": 5,
  "type": "table",
  "enabled": true,
  "title": "My New Slide",
  "data_source": "my_data",
  "config": {
    "columns": [
      {"name": "Column 1", "width_cm": 5.0, "align": "left"}
    ]
  }
}
Changing Colors
Edit the
styling.colors
section in
config.json
:

"colors": {
  "my_color": [255, 0, 0]
}
Modifying Block Sizes
Edit
block_sizes
in
config.json
:

"block_sizes": {
  "standard_width_cm": 3.0,
  "standard_height_cm": 0.8
}
Adding Components
Edit
components_data.json
and add to the appropriate array:

{
  "id": "60",
  "name": "New Component",
  "area": "New Area",
  "layer": "New Layer",
  "tooling_status": "Strategic Tooling"
}
Examples
Disable Colors
"styling": {
  "use_colors": false
}
Change Slide Order
Modify
slide_number
in each slide configuration.

Disable a Slide
{
  "slide_number": 2,
  "enabled": false
}
File Structure
sky_data_ppt_generator/
├── config.json                 # Main configuration
├── components_data.json       # Component data
├── generate_ppt.py            # Generator program
├── README.md                  # This file
└── Sky_Data_AI_Platform.pptx  # Generated output
Troubleshooting
Import Error
pip install --upgrade python-pptx
JSON Syntax Error
Validate your JSON files:

python -m json.tool config.json
python -m json.tool components_data.json
Missing Data
Ensure all
data_source
references in config.json exist in components_data.json.

License
Internal use only - Sky Data Platform Team


---

## Usage Examples

### 1. Basic Generation
```bash
python generate_ppt.py
2. Custom Output
python generate_ppt.py --output MyPresentation.pptx
3. Different Config
python generate_ppt.py --config custom_config.json --data custom_data.json
4. Enable Colors
Edit
config.json
:

"styling": {
  "use_colors": true
}
5. Change Block Size
Edit
config.json
:

"block_sizes": {
  "standard_width_cm": 3.0,
  "standard_height_cm": 0.8
}
Key Benefits
✅ Separation of Concerns: Configuration, data, and logic are separate ✅ Easy Maintenance: Update JSON files without touching code ✅ Reusable: Use same generator for different presentations ✅ Version Control Friendly: JSON files are easy to diff and merge ✅ Extensible: Add new slide types or layouts easily

This configurable approach makes it easy to maintain and update the presentation structure without modifying the Python code!