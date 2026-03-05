# Accessibility Guide

## Overview

This guide documents the accessibility features implemented in the SugandhSetu UI and provides testing procedures to ensure WCAG AA compliance.

## Implemented Features

### 1. Skip Navigation Links
- **Location**: Top of every page
- **Purpose**: Allows keyboard users to bypass repetitive navigation
- **Implementation**: `SkipNavigation` component
- **WCAG Criteria**: 2.4.1 Bypass Blocks (Level A)

### 2. ARIA Labels and Roles
All interactive elements have appropriate ARIA attributes:
- `role` attributes for semantic meaning
- `aria-label` for accessible names
- `aria-describedby` for additional context
- `aria-invalid` for form validation states
- `aria-required` for required form fields
- `aria-live` regions for dynamic content updates
- `aria-modal` for modal dialogs
- `aria-current` for navigation state

### 3. Keyboard Navigation
All interactive elements are keyboard accessible:
- **Tab**: Navigate forward through interactive elements
- **Shift + Tab**: Navigate backward
- **Enter/Space**: Activate buttons and links
- **Escape**: Close modals and dialogs
- **Arrow keys**: Navigate within components (where applicable)

### 4. Focus Management
- **Focus Trap**: Modals trap focus within the dialog
- **Focus Restore**: Focus returns to trigger element when modal closes
- **Focus Visible**: Clear visual indicators for keyboard focus
- **Route Focus**: Main heading receives focus on route changes

### 5. High Contrast Mode
- **Toggle**: Available in Layout sidebar and mobile header
- **System Preference**: Respects `prefers-contrast: high` media query
- **Persistence**: User preference saved in localStorage
- **Color Contrast**: All text meets WCAG AA standards (4.5:1 for normal text, 3:1 for large text)

### 6. Color Contrast
All color combinations meet WCAG AA standards:
- Normal text: 4.5:1 contrast ratio
- Large text (18pt+): 3:1 contrast ratio
- Interactive elements: 3:1 contrast ratio

### 7. Form Accessibility
- All form inputs have associated labels
- Required fields marked with `aria-required`
- Validation errors announced to screen readers
- Error messages linked with `aria-describedby`
- Clear focus indicators on all form controls

### 8. Semantic HTML
- Proper heading hierarchy (h1 → h2 → h3)
- Semantic landmarks (`<header>`, `<nav>`, `<main>`, `<footer>`)
- Lists use `<ul>`, `<ol>`, and `<li>` elements
- Buttons use `<button>` elements
- Links use `<a>` elements

### 9. Screen Reader Support
- Descriptive alt text for images
- ARIA live regions for dynamic content
- Hidden decorative elements with `aria-hidden="true"`
- Screen reader only text with `.sr-only` class

### 10. Reduced Motion Support
- Respects `prefers-reduced-motion` media query
- Animations disabled for users who prefer reduced motion

## Testing Procedures

### Keyboard Navigation Testing

1. **Tab Navigation**
   - Press Tab to navigate through all interactive elements
   - Verify focus indicator is visible on each element
   - Ensure logical tab order (left to right, top to bottom)

2. **Skip Navigation**
   - Press Tab on page load
   - Verify "Skip to main content" link appears
   - Press Enter to skip to main content
   - Verify focus moves to main content area

3. **Modal Focus Trap**
   - Open feedback modal
   - Press Tab repeatedly
   - Verify focus stays within modal
   - Press Escape to close
   - Verify focus returns to trigger button

4. **Form Navigation**
   - Navigate through login form with Tab
   - Verify all inputs are reachable
   - Submit form with Enter key
   - Verify error messages are announced

### Screen Reader Testing

#### NVDA (Windows)
1. Start NVDA (Ctrl + Alt + N)
2. Navigate with arrow keys
3. Verify all content is announced
4. Test form inputs and buttons
5. Verify ARIA labels are read correctly

#### JAWS (Windows)
1. Start JAWS
2. Use virtual cursor to navigate
3. Test interactive elements
4. Verify landmarks are announced
5. Test form validation announcements

#### VoiceOver (macOS)
1. Enable VoiceOver (Cmd + F5)
2. Navigate with VO + arrow keys
3. Test rotor navigation (VO + U)
4. Verify all interactive elements
5. Test form controls

### Color Contrast Testing

1. **Automated Testing**
   ```bash
   # Install axe-core
   npm install -D @axe-core/cli
   
   # Run accessibility audit
   npx axe http://localhost:5173 --tags wcag2aa
   ```

2. **Manual Testing**
   - Use browser DevTools color picker
   - Check contrast ratios for all text
   - Verify minimum 4.5:1 for normal text
   - Verify minimum 3:1 for large text

3. **High Contrast Mode**
   - Toggle high contrast mode
   - Verify all text is readable
   - Check interactive elements are visible
   - Test with Windows High Contrast mode

### Browser Testing

Test in the following browsers:
- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Android)

### Assistive Technology Testing

1. **Screen Readers**
   - NVDA (Windows)
   - JAWS (Windows)
   - VoiceOver (macOS/iOS)
   - TalkBack (Android)

2. **Magnification**
   - Test at 200% zoom
   - Verify no horizontal scrolling
   - Check text reflow

3. **Voice Control**
   - Test with Dragon NaturallySpeaking
   - Verify all interactive elements are voice-controllable

## Common Issues and Solutions

### Issue: Focus not visible
**Solution**: Ensure `:focus-visible` styles are applied with sufficient contrast

### Issue: Screen reader not announcing changes
**Solution**: Add `aria-live` regions for dynamic content

### Issue: Modal focus not trapped
**Solution**: Verify `useFocusTrap` hook is properly implemented

### Issue: Skip link not working
**Solution**: Ensure target element has `id="main-content"`

### Issue: Form errors not announced
**Solution**: Add `role="alert"` and `aria-live="assertive"` to error messages

## WCAG 2.1 AA Compliance Checklist

### Perceivable
- [x] 1.1.1 Non-text Content (Level A)
- [x] 1.3.1 Info and Relationships (Level A)
- [x] 1.3.2 Meaningful Sequence (Level A)
- [x] 1.3.3 Sensory Characteristics (Level A)
- [x] 1.4.1 Use of Color (Level A)
- [x] 1.4.3 Contrast (Minimum) (Level AA)
- [x] 1.4.4 Resize Text (Level AA)
- [x] 1.4.10 Reflow (Level AA)
- [x] 1.4.11 Non-text Contrast (Level AA)
- [x] 1.4.12 Text Spacing (Level AA)

### Operable
- [x] 2.1.1 Keyboard (Level A)
- [x] 2.1.2 No Keyboard Trap (Level A)
- [x] 2.1.4 Character Key Shortcuts (Level A)
- [x] 2.4.1 Bypass Blocks (Level A)
- [x] 2.4.2 Page Titled (Level A)
- [x] 2.4.3 Focus Order (Level A)
- [x] 2.4.4 Link Purpose (In Context) (Level A)
- [x] 2.4.5 Multiple Ways (Level AA)
- [x] 2.4.6 Headings and Labels (Level AA)
- [x] 2.4.7 Focus Visible (Level AA)

### Understandable
- [x] 3.1.1 Language of Page (Level A)
- [x] 3.2.1 On Focus (Level A)
- [x] 3.2.2 On Input (Level A)
- [x] 3.2.3 Consistent Navigation (Level AA)
- [x] 3.2.4 Consistent Identification (Level AA)
- [x] 3.3.1 Error Identification (Level A)
- [x] 3.3.2 Labels or Instructions (Level A)
- [x] 3.3.3 Error Suggestion (Level AA)
- [x] 3.3.4 Error Prevention (Legal, Financial, Data) (Level AA)

### Robust
- [x] 4.1.1 Parsing (Level A)
- [x] 4.1.2 Name, Role, Value (Level A)
- [x] 4.1.3 Status Messages (Level AA)

## Resources

- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/)
- [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/)
- [axe DevTools](https://www.deque.com/axe/devtools/)
- [NVDA Screen Reader](https://www.nvaccess.org/)

## Maintenance

### Regular Testing Schedule
- Run automated tests on every PR
- Manual keyboard testing weekly
- Screen reader testing monthly
- Full WCAG audit quarterly

### Updating Accessibility Features
When adding new components:
1. Add appropriate ARIA labels
2. Ensure keyboard navigation works
3. Test with screen readers
4. Verify color contrast
5. Add to accessibility test suite

## Contact

For accessibility questions or issues, contact the development team or file an issue in the project repository.
