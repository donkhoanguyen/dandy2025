# Pitch Deck - Relationship Quest Agent

An interactive HTML slide deck for presenting Relationship Quest Agent.

## Features

- **10 slides** covering the complete pitch
- **Keyboard navigation** (arrow keys, space, Page Up/Down)
- **Touch/swipe support** for mobile devices
- **Progress bar** showing presentation progress
- **Smooth transitions** between slides
- **Responsive design** for different screen sizes
- **Fullscreen mode** (press 'F')

## Usage

### Opening the Deck

Simply open `index.html` in a web browser:

```bash
# Option 1: Open directly
open index.html

# Option 2: Serve with a local server (recommended)
python3 -m http.server 8000
# Then visit http://localhost:8000
```

### Navigation

- **Next slide**: Right arrow (→), Space, Page Down, or click right side of slide
- **Previous slide**: Left arrow (←), Page Up, or click left side of slide
- **First slide**: Home key
- **Last slide**: End key
- **Fullscreen**: Press 'F'
- **Touch/Swipe**: Swipe left/right on mobile devices

### Slide Structure

1. **Title Slide** - Relationship Quest Agent introduction
2. **Problem** - Locket is passive, relationship decay
3. **Solution** - AI-powered relationship assistant
4. **How It Works** - 4-step flow diagram
5. **Demo - Capture** - Memory capture interface
6. **Demo - Extraction** - AI extraction process
7. **Demo - Quests** - Proactive quest examples
8. **Impact** - Social health benefits
9. **Business Model** - Target market and strategy
10. **Closing** - Final statement

## Customization

### Colors

Edit the CSS variables in `style.css`:

```css
:root {
    --primary-color: #6366f1;
    --secondary-color: #8b5cf6;
    --accent-color: #ec4899;
    /* ... */
}
```

### Content

Edit the HTML in `index.html` to modify slide content. Each slide is a `<section>` element with class `slide`.

### Styling

All styles are in `style.css`. The deck uses a modern gradient background and card-based design.

## Tips for Presentation

1. **Practice**: Time yourself to ensure you hit 3 minutes
2. **Fullscreen**: Use fullscreen mode (F key) for a cleaner presentation
3. **Backup**: Have screenshots ready in case demo doesn't work
4. **Navigation**: Practice using keyboard shortcuts
5. **Mobile**: Test on mobile if presenting from a tablet/phone

## Browser Compatibility

- Chrome/Edge: Full support
- Firefox: Full support
- Safari: Full support
- Mobile browsers: Touch/swipe supported

## Files

- `index.html` - Main HTML file with all slides
- `style.css` - All styling and animations
- `script.js` - Navigation and interaction logic
- `README.md` - This file

## License

MIT

