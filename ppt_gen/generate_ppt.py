"""
Hierarchical PowerPoint Generator with Optimal Space Allocation
- Nested blocks: Area headers contain component blocks
- Efficient horizontal and vertical packing
- No wasted space
"""

import json
import sys
from collections import defaultdict
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

class PPTGenerator:
    def __init__(self, config_file='config.json', data_file='components_data.json'):
        """Initialize generator"""
        try:
            print(f"Loading config from: {config_file}")
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = json.loads(f.read())
            
            print(f"Loading data from: {data_file}")
            with open(data_file, 'r', encoding='utf-8') as f:
                self.data = json.loads(f.read())
                
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
        
        self.prs = None
        self.colors = self._load_colors()
        print("✅ Configuration loaded successfully")
        
    def _load_colors(self):
        """Load colors"""
        colors = {}
        for name, rgb in self.config['styling']['colors'].items():
            colors[name] = RGBColor(rgb[0], rgb[1], rgb[2])
        return colors
    
    def _get_color(self, color_name):
        """Get color by name"""
        return self.colors.get(color_name, self.colors['black'])
    
    def create_text_box(self, slide, left_cm, top_cm, width_cm, height_cm, text, 
                        font_size=8, bold=False, align=PP_ALIGN.CENTER, 
                        fill_color='white', border_width=0.75):
        """Create a text box"""
        textbox = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Cm(left_cm), Cm(top_cm), Cm(width_cm), Cm(height_cm)
        )
        
        textbox.fill.solid()
        textbox.fill.fore_color.rgb = self._get_color(fill_color)
        textbox.line.color.rgb = self._get_color('black')
        textbox.line.width = Pt(border_width)
        
        text_frame = textbox.text_frame
        text_frame.text = str(text)
        text_frame.word_wrap = True
        text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        text_frame.margin_left = Pt(2)
        text_frame.margin_right = Pt(2)
        text_frame.margin_top = Pt(2)
        text_frame.margin_bottom = Pt(2)
        
        paragraph = text_frame.paragraphs[0]
        paragraph.alignment = align
        paragraph.font.size = Pt(font_size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = self._get_color('black')
        
        return textbox
    
    def create_title_slide(self):
        """Create title slide"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        
        self.create_text_box(
            slide, 5, 8, 19.7, 2,
            self.config['presentation']['title'],
            font_size=24, bold=True
        )
        
        total = len(self.data.get('sky_data_capabilities', []))
        self.create_text_box(
            slide, 7, 11, 15.7, 1.5,
            f"Total Components: {total}\nHierarchical Block Layout\nOptimized Space Allocation",
            font_size=12
        )
        
        print(f"✅ Slide 1: Title slide created")
    
    def calculate_optimal_layout(self, num_blocks, available_width, block_width, spacing):
        """Calculate optimal number of columns"""
        max_cols = int((available_width + spacing) / (block_width + spacing))
        return min(max_cols, num_blocks)
    
    def calculate_group_dimensions(self, num_items, blocks_per_row, block_width, block_height, spacing):
        """Calculate dimensions needed for a group"""
        num_rows = (num_items + blocks_per_row - 1) // blocks_per_row
        width = blocks_per_row * (block_width + spacing) - spacing
        height = num_rows * (block_height + spacing) - spacing
        return width, height, num_rows
    
    def create_hierarchical_block_diagram(self, slide_config):
        """Create hierarchical block diagram with nested components"""
        data_source = slide_config['data_source']
        data = self.data.get(data_source, [])
        config = slide_config['config']
        
        # Group data by layer and area
        grouped = defaultdict(lambda: defaultdict(list))
        for item in data:
            layer = item.get('layer', 'Unknown')
            area = item.get('area', 'Unknown')
            grouped[layer][area].append(item)
        
        # Sort layers and areas
        layer_order = ['Marketplace', 'Pod Tools', 'Common Services']
        sorted_layers = sorted(grouped.keys(), key=lambda x: layer_order.index(x) if x in layer_order else 999)
        
        # Layout parameters
        block_width = self.config['block_sizes']['standard_width_cm']
        block_height = self.config['block_sizes']['standard_height_cm']
        spacing = config.get('spacing_cm', 0.05)
        padding = 0.15
        header_height = 0.5
        
        # Available space
        page_left = 0.5
        page_top = 1.8
        page_width = 28.7
        max_page_height = 19.5
        
        # Create first slide
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        
        # Title
        self.create_text_box(
            slide, 0.5, 0.3, 28.7, 0.8,
            f"{slide_config['title']} ({len(data)} Components)",
            font_size=14, bold=True
        )
        
        current_top = page_top
        slide_count = 1
        
        for layer in sorted_layers:
            areas = grouped[layer]
            
            # Layer header
            layer_start_top = current_top
            
            self.create_text_box(
                slide, page_left, current_top, page_width, 0.6,
                f"LAYER: {layer}",
                font_size=11, bold=True,
                fill_color='gray_light',
                border_width=1.5
            )
            current_top += 0.7
            
            # Calculate optimal layout for areas in this layer
            area_blocks = []
            for area_name in sorted(areas.keys()):
                items = areas[area_name]
                area_blocks.append({
                    'name': area_name,
                    'items': items,
                    'count': len(items)
                })
            
            # Pack areas efficiently
            current_left = page_left
            row_max_height = 0
            
            for area_block in area_blocks:
                area_name = area_block['name']
                items = area_block['items']
                num_items = len(items)
                
                # Calculate optimal columns for this area
                available_width = page_width - (current_left - page_left)
                max_cols = self.calculate_optimal_layout(num_items, available_width - 2*padding, block_width, spacing)
                
                # If doesn't fit, move to next row
                if max_cols < 1:
                    current_left = page_left
                    current_top += row_max_height + 0.2
                    row_max_height = 0
                    max_cols = self.calculate_optimal_layout(num_items, page_width - 2*padding, block_width, spacing)
                
                # Calculate area box dimensions
                area_width, area_height, num_rows = self.calculate_group_dimensions(
                    num_items, max_cols, block_width, block_height, spacing
                )
                area_width += 2 * padding
                area_height += header_height + 2 * padding
                
                # Check if we need a new slide
                if current_top + area_height > max_page_height:
                    slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
                    slide_count += 1
                    self.create_text_box(
                        slide, 0.5, 0.3, 28.7, 0.6,
                        f"{layer} (continued)",
                        font_size=12, bold=True
                    )
                    current_top = 1.2
                    current_left = page_left
                    row_max_height = 0
                
                # Draw area container
                self.create_text_box(
                    slide, current_left, current_top, area_width, area_height,
                    "",
                    fill_color='white',
                    border_width=1.5
                )
                
                # Area header
                self.create_text_box(
                    slide, current_left + padding, current_top + padding, 
                    area_width - 2*padding, header_height,
                    f"{area_name} ({num_items})",
                    font_size=8, bold=True,
                    fill_color='gray_light'
                )
                
                # Component blocks inside area
                comp_left = current_left + padding
                comp_top = current_top + padding + header_height + padding
                col = 0
                
                for item in items:
                    self.create_text_box(
                        slide, comp_left, comp_top, block_width, block_height,
                        item['name'],
                        font_size=5
                    )
                    
                    comp_left += block_width + spacing
                    col += 1
                    
                    if col >= max_cols:
                        comp_left = current_left + padding
                        comp_top += block_height + spacing
                        col = 0
                
                # Update position for next area
                current_left += area_width + 0.2
                row_max_height = max(row_max_height, area_height)
                
                # If we've filled the width, move to next row
                if current_left + 3.0 > page_left + page_width:
                    current_left = page_left
                    current_top += row_max_height + 0.2
                    row_max_height = 0
            
            # Move to next layer
            if row_max_height > 0:
                current_top += row_max_height + 0.3
            else:
                current_top += 0.1
        
        print(f"✅ Block diagram created across {slide_count} slide(s)")
        print(f"📊 All {len(data)} components visible")
    
    def generate(self, output_file='output.pptx'):
        """Generate presentation"""
        print("="*60)
        print("Starting PowerPoint Generation")
        print("="*60)
        
        self.prs = Presentation()
        self.prs.slide_width = Cm(self.config['presentation']['slide_width_cm'])
        self.prs.slide_height = Cm(self.config['presentation']['slide_height_cm'])
        
        for slide_config in self.config['slides']:
            if not slide_config.get('enabled', True):
                continue
            
            if slide_config['type'] == 'title':
                self.create_title_slide()
            elif slide_config['type'] == 'block_diagram':
                self.create_hierarchical_block_diagram(slide_config)
        
        self.prs.save(output_file)
        
        print("\n" + "="*60)
        print(f"✅ Presentation saved as: {output_file}")
        print("="*60)
        print(f"📐 Block size: 2.2cm × 0.65cm")
        print(f"📦 Hierarchical layout with nested components")
        print(f"🎯 Optimized space allocation")
        print("\n✨ Done!")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate hierarchical block diagram PowerPoint')
    parser.add_argument('--config', default='config.json')
    parser.add_argument('--data', default='components_data.json')
    parser.add_argument('--output', default='Sky_Data_Hierarchical.pptx')
    
    args = parser.parse_args()
    
    try:
        generator = PPTGenerator(args.config, args.data)
        generator.generate(args.output)
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()