# CSS Organization Structure

This directory contains the organized CSS files for the Food Website project.

## Directory Structure

```
static/css/
├── base/
│   └── base.css          # Base styles, typography, utilities
├── components/
│   ├── navbar.css        # Base navbar component styles
│   └── navbar-birthday.css # Birthday party themed navbar
├── js/
│   └── navbar.js         # Navbar enhancement JavaScript
├── pages/
│   ├── services.css      # Services page specific styles
│   └── birthday_party.css # Birthday party page specific styles
├── vendor/               # Third-party CSS files
├── style.css            # Main stylesheet that imports all others
└── README.md            # This file
```

## File Descriptions

### Base Styles (`base/base.css`)
- CSS reset and base styles
- Typography definitions
- Common utility classes
- Global color variables
- Button and card base styles
- Animation keyframes

### Component Styles (`components/`)
- Reusable component styles
- Navbar styling with modern effects
- Dropdown menus
- Badges and notifications
- User avatar styles

### Page-Specific Styles (`pages/`)
- Individual page styling
- Services page with enhanced cards
- Hero sections
- Page-specific animations

### Main Stylesheet (`style.css`)
- Imports all other CSS files
- Global overrides
- CSS custom properties
- Print styles
- Scrollbar customization

## Usage

The main `style.css` file is included in the base template and automatically imports all other stylesheets. For page-specific styles, use the `extra_css` block in templates:

```html
{% block extra_css %}
<link rel="stylesheet" href="{% static 'css/pages/services.css' %}">
{% endblock %}
```

## Best Practices

1. **Modularity**: Keep styles organized by component and page
2. **Naming**: Use descriptive class names with BEM methodology when possible
3. **Responsive**: Include mobile-first responsive design
4. **Performance**: Use CSS custom properties for consistent theming
5. **Maintainability**: Comment complex styles and group related properties

## Color Palette

- Primary: `#f4b400` (Golden Yellow)
- Secondary: `#ff7e00` (Orange)
- Dark: `#333` (Dark Gray)
- Light: `#f8f9fa` (Light Gray)

## Browser Support

- Modern browsers (Chrome, Firefox, Safari, Edge)
- CSS Grid and Flexbox support required
- CSS Custom Properties support required
