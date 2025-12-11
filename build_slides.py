
import re
import os

HOST_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_FILE = os.path.join(HOST_DIR, 'slide html.txt')
OUTPUT_FILE = os.path.join(HOST_DIR, 'presentation/index.html')

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
    <title>edQorta Presentation</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet"/>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet"/>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { 
            background-color: #0f172a; 
            margin: 0; 
            padding: 0; 
            overflow: hidden; 
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100vh;
            width: 100vw;
        }
        
        #stage {
            width: 1280px;
            height: 720px;
            position: relative;
            background: white;
            box-shadow: 0 0 50px rgba(0,0,0,0.5);
            /* Transform origin for scaling */
            transform-origin: center center;
        }

        .slide {
            display: none;
            width: 100%;
            height: 100%;
            position: absolute;
            top: 0;
            left: 0;
            overflow: hidden; /* Ensure content doesn't spill out */
        }
        
        .slide.active { display: block; }
        
        /* Controls */
        .controls {
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 9999;
            display: flex;
            gap: 10px;
            background: rgba(15, 23, 42, 0.8);
            padding: 10px 20px;
            border-radius: 999px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(8px);
        }
        .btn {
            background: transparent;
            color: white;
            border: none;
            cursor: pointer;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: bg 0.2s;
        }
        .btn:hover { background: rgba(255,255,255,0.1); }
        .counter { color: #94a3b8; font-family: monospace; display: flex; align-items: center; }
        
        /* Injected CSS from slides */
        %CUSTOM_CSS%
    </style>
</head>
<body>

<div id="stage">
    %SLIDES_HTML%
</div>

<div class="controls">
    <button class="btn" onclick="prev()"><i class="fas fa-chevron-left"></i></button>
    <div class="counter"><span id="curr">1</span>/<span id="total">20</span></div>
    <button class="btn" onclick="next()"><i class="fas fa-chevron-right"></i></button>
    <button class="btn" onclick="toggleFS()"><i class="fas fa-expand"></i></button>
</div>

<script>
    let current = 1;
    const total = %TOTAL_SLIDES%;
    const stage = document.getElementById('stage');

    function show(n) {
        if (n < 1) n = 1;
        if (n > total) n = total;
        document.querySelectorAll('.slide').forEach(s => s.classList.remove('active'));
        document.getElementById('slide-'+n).classList.add('active');
        document.getElementById('curr').innerText = n;
        current = n;
    }
    
    function next() { show(current + 1); }
    function prev() { show(current - 1); }
    function toggleFS() { !document.fullscreenElement ? document.documentElement.requestFullscreen() : document.exitFullscreen(); }

    document.addEventListener('keydown', e => {
        if(e.key === 'ArrowRight' || e.key === ' ' || e.key === 'Enter') next();
        if(e.key === 'ArrowLeft') prev();
    });

    function fitStage() {
        const sw = 1280;
        const sh = 720;
        const ww = window.innerWidth;
        const wh = window.innerHeight;
        
        // Calculate Scale
        const scale = Math.min(ww / sw, wh / sh);
        
        // Apply
        stage.style.transform = `scale(${scale * 0.95})`; // 0.95 for small Margin
    }
    
    window.addEventListener('resize', fitStage);
    fitStage();
</script>
</body>
</html>
"""

def process_file():
    with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
        raw_data = f.read()

    # Split logic: The user file has "Slide 1", "Slide 2", etc.
    # We use regex to split but keep the content.
    # re.split includes the capture group if parentheses are used.
    # We want to identify the sections.
    
    # Pattern: ^Slide \d+\s*$
    # We will split by this pattern.
    
    parts = re.split(r'(Slide \d+)', raw_data)
    
    slides = []
    collected_css = []
    
    # The split result: ['', 'Slide 1', '\n<!DOCTYPE...', 'Slide 2', '\n<!DOCTYPE...', ...]
    # We iterate and pair them.
    
    current_slide_num = 0
    current_html = ""
    
    for part in parts:
        if part.strip().startswith("Slide "):
            try:
                current_slide_num = int(part.replace("Slide ", ""))
            except:
                pass
        elif "<!DOCTYPE" in part or "<html" in part:
            # This is the content for the previously found slide number
            # Cleanup: extract content inside <body>...</body> using regex or simple parsing
            # Also extract <style>...</style> content to merge.
            
            # CSS Extraction
            style_matches = re.findall(r'<style>(.*?)</style>', part, re.DOTALL)
            for css in style_matches:
                collected_css.append(css)
            
            # Body Extraction (inner 1280px container)
            # Strategy: The original file has <body ...> <div class="w-[1280px]..."> ... </div> </body>
            # We want that 1280px div.
            
            # Simple approach: Find the first div that matches the dimensions roughly or just take body inner.
            # actually we can just take everything inside <body> tag.
            body_match = re.search(r'<body[^>]*>(.*?)</body>', part, re.DOTALL)
            if body_match:
                inner = body_match.group(1).strip()
                
                # ------ MODIFICATIONS ------
                
                # SLIDE 2: Amaka Image
                if current_slide_num == 2:
                     inner = inner.replace('https://page.gensparksite.com/slides_images/50533739605ac0bd6f9d8a668c1bc427.webp', 'images/amaka.png')
                
                # SLIDE 3: EFCC Letter Fixes
                if current_slide_num == 3:
                    # 1. Force the image container to be full size 65% width
                    # The right side container is: <div class="w-[65%] ...">
                    # We want to remove padding `p-12`.
                    inner = inner.replace('p-12', 'p-0', 1) 
                    # Note: There are two p-12 in slide 3. 
                    # 1st is Left Content (35%) -> p-12. We want to keep that? Actually user said "slide 3 have some text hidden by screen at the buttom".
                    # The left text col has p-12. If text is hidden, p-12 is 3rem (48px). Reducing it helps.
                    # Let's reduce left padding too.
                    # replacing ALL p-12 on this slide with p-6 might differ.
                    
                    # Specific replacements:
                    # Left side: `class="w-[35%] h-full p-12 ..."`
                    inner = inner.replace('class="w-[35%] h-full p-12', 'class="w-[35%] h-full p-8')
                    
                    # Right side: `class="w-[65%] h-full bg-black/20 relative flex items-center justify-center p-12"`
                    # We want NO PADDING here to let image fill.
                    inner = inner.replace('class="w-[65%] h-full bg-black/20 relative flex items-center justify-center p-12"', 
                                          'class="w-[65%] h-full bg-black/20 relative flex items-center justify-center p-0 overflow-hidden"')
                                          
                    # Now replace the dashed placeholder box with the actual image
                    # Target: `<div class="relative w-full h-full max-w-2xl bg-gray-800 ...">`
                    # We want to replace it entirely with our image.
                    # We can target the inner content again.
                    
                    if 'Insert EFCC Letter Photo Here' in inner:
                        # We use a broader regex to capture the placeholder block
                        # The placeholder block is inside the 65% col.
                        # It starts with <div class="relative w-full h-full max-w-2xl
                        # We just want an img tag there.
                        
                        # Let's replace the whole placeholder container logic.
                        # Since we removed padding on parent, if we put an img w-full h-full object-fill it will cover 65% of screen.
                        
                        # Regex to Find the Placeholder Container
                        # It contains "Insert EFCC Letter Photo Here"
                        # We just blindly replace the entire inner content of the 65% column? no hard to regex.
                        
                        # We will replace the "Document Container" block.
                        # Start: <div class="relative w-full h-full max-w-2xl
                        # End: </div> ... </div> (nested)
                        
                        # Easier: Just replace the content inside the parent we just modified (p-0).
                        # The parent is `... justify-center p-0 overflow-hidden">`.
                        # Followed by content.
                        
                        # Let's rely on string replacement of the specific block header
                        inner = inner.replace(
                            'max-w-2xl bg-gray-800 rounded-xl border-2 border-dashed border-gray-600',
                            'w-full h-full bg-gray-900 border-none'
                        )
                        
                        # Now put the image inside.
                        # Find "Insert EFCC Letter..." text block and replace with Image.
                        placeholder_regex = r'<div class="text-center p-8">.*?</div>'
                        img_html = '<img src="images/efcc.jpg" class="w-full h-full object-fill" alt="EFCC Letter" style="object-fit: fill;">'
                        inner = re.sub(placeholder_regex, img_html, inner, flags=re.DOTALL)
                        
                        # Also styling cleanup: remove corners/decorations from placeholder if they exist
                        # "Simulation of document corners..."
                        # We can just leave them or remove them. They might overlap image.
                        # Let's just overlay the image absolutely if possible.
                        # new approach:
                        img_overlay = f'<div class="absolute inset-0 z-50"><img src="images/efcc.jpg" class="w-full h-full" style="object-fit: fill;" alt="EFCC"></div>'
                        # Append this to the end of the right col? complicated.
                        
                        # The regex replace above puts it inside the flow. object-fill w-full h-full should work if container is w-full h-full.
                        # We set container to w-full h-full above.
                
                # SLIDE 20: Past/Future
                if current_slide_num == 20:
                    inner = inner.replace('https://www.genspark.ai/image_placeholder.png', 'images/past.png')
                    inner = inner.replace('https://page.gensparksite.com/slides_images/38e7551ebf5d47bc44e7757b3e1f26be.webp', 'images/future.png')

                slides.append((current_slide_num, inner))

    # Build HTML
    slides.sort(key=lambda x: x[0])
    
    html_slides = []
    for num, content in slides:
        html_slides.append(f'<div id="slide-{num}" class="slide {( "active" if num==1 else "" )}">\n{content}\n</div>')
        
    final_css = "\n".join(set(collected_css)) # dedup CSS
    
    out = TEMPLATE.replace('%SLIDES_HTML%', "\n".join(html_slides))
    out = out.replace('%CUSTOM_CSS%', final_css)
    out = out.replace('%TOTAL_SLIDES%', str(len(slides)))
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(out)
    
    print(f"Build complete. {len(slides)} slides.")

if __name__ == '__main__':
    process_file()
