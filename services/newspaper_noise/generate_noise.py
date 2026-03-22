"""Newspaper grain/noise texture generator."""

from PIL import Image
import random
import os
from typing import Optional


def generate_noise_texture(
    width: int = 150,
    height: int = 150,
    quality: int = 60,
    output_path: Optional[str] = None,
) -> dict:
    """
    Generate a newspaper grain texture.
    
    Args:
        width: Image width in pixels
        height: Image height in pixels
        quality: WebP quality (1-100)
        output_path: Optional output path. If None, uses default location.
    
    Returns:
        dict with 'success', 'output_path', and 'size' keys
    """
    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(__file__), "..", "public", "noise.webp"
        )
    
    try:
        img = Image.new("L", (width, height))
        pixels = []
        
        for y in range(height):
            row = []
            for x in range(width):
                val = random.randint(200, 255)
                row.append(val)
            pixels.append(row)
        
        flat_pixels = [p for row in pixels for p in row]
        img.putdata(flat_pixels)
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        img.save(output_path, "WEBP", quality=quality)
        
        size = os.path.getsize(output_path)
        
        return {
            'success': True,
            'output_path': output_path,
            'size': size,
            'size_formatted': f"{size / 1024:.1f} KB",
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
        }


# CLI execution
if __name__ == "__main__":
    result = generate_noise_texture()
    if result['success']:
        print(f"Generated newspaper grain texture")
        print(f"Output: {result['output_path']}")
        print(f"Size: {result['size']} bytes ({result['size_formatted']})")
    else:
        print(f"Error: {result['error']}")
 
