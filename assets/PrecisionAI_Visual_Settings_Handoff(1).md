# PRECISION AI — VISUAL SETTINGS HANDOFF

**Status:** Updated handoff requirements and current layout proposal for later implementation; **not yet coded or rendered**.

## Scope and preservation
- Organize VISUAL controls across the existing left customization panel and the controls associated with the right-side Active/Skeleton Preview, as described below. This is a **layout proposal under discussion**, not authorization to modify the reference image.
- **Do not alter the Skeleton Preview** artwork, layout, heading, toggle, skeleton, detection box, health bar, text, background, or styling.
- Preserve the rest of the existing UI, including the Precision AI logo, navigation, colors, and other tabs.
- This document records intended functionality and UI organization; it is not authorization to regenerate or modify the image.

## Updated control-type rules — application-wide
- **Checkboxes are replaced with toggle switches** for ON/OFF activation. Do not use checkbox-style controls for these settings.
- **Toggles** activate or deactivate features; they are not substitutes for option selectors.
- **Dropdowns** remain dropdowns for choosing among options (e.g., Regular Box / Corner Box, Aim Bone, tracer positions).
- **Sliders** remain sliders for adjustable values; **numeric inputs** remain numeric inputs where specified.
- **Color pickers** remain color pickers, with their expandable square color field and rainbow hue selector.
- A feature may have a toggle **and** a dropdown/color picker: the toggle activates it, while the other control chooses how it looks or behaves.
- Do not add unnecessary toggles to options that only require selection.

## Proposed division of VISUAL controls (still brainstorming)
- **Right side, associated with the existing Active/Skeleton Preview:** group feature activation toggles such as Draw FOV Circle, Draw Target Boxes, Draw Target Tracers, their respective Draw Outlines toggles, and the existing Skeleton Preview toggle. The **preview artwork, size, position, appearance, and existing toggle must remain unchanged**; exact placement of any additional controls has **not** been finalized.
- **Left customization box:** group appearance/selection controls under clearly labeled headings, including FOV Circle Color, Boxes Type, Boxes Color, Aim Bone, Tracers From, Tracers To, and Tracers Color. Use dropdowns or expandable color pickers according to the control-type rules above.
- Retain independently collapsible VISUAL groups and compact color pickers. Adapt the group layout to this proposed left/right split **only after final placement is approved**.
- This proposed division supersedes the older assumption that **all** VISUAL controls must be placed in the left panel; it does not authorize any changes to the Skeleton Preview itself.

## VISUAL settings

### 1. FOV Circle (collapsible)
- Draw FOV Circle — ON/OFF.
- Draw Outlines — ON/OFF.
- FOV Circle Color — expandable color picker with a square saturation/value selection area and a vertical rainbow hue selector, as shown in the supplied reference screenshot.

### 2. Aim Bone (collapsible)
- Aim Bone selection — Head / Neck / Torso / Custom.

### 3. Target Boxes (collapsible)
- Draw Target Boxes — ON/OFF.
- Draw Outlines — ON/OFF.
- Boxes Type — Regular Box / Corner Box.
- Boxes Color — expandable color picker with a square saturation/value selection area and vertical rainbow hue selector.
- Performance note, conditionally displayed when Target Boxes is enabled: **“Note: Using this WILL reduce ai fps and detection quality.”** (Reference screenshot wording.)

### 4. Target Tracers (collapsible)
- Draw Target Tracers — ON/OFF.
- Draw Outlines — ON/OFF.
- Tracers From — Screen Centre / Screen Bottom.
- Tracers To — Aim Bone / Target Bottom.
- Tracers Color — expandable color picker with a square saturation/value selection area and vertical rainbow hue selector.
- Performance note, conditionally displayed when Target Tracers is enabled: **“Note: Using this WILL reduce ai fps and detection quality.”** (Reference screenshot wording.)

### 5. Color picker behavior
- All three visual effects (FOV Circle, Target Boxes, Target Tracers) have their own configurable color picker.
- Include a compact disclosure/expand control so the color-selection UI does not occupy panel space until opened.
- Color controls should support the range illustrated by the reference images, including rainbow hue selection; retain chosen values when collapsed.

### 6. General performance warning / Skeleton Preview-related notification
- Include a **warning icon** and the exact message: **“Enabling multiple visual effects may reduce FPS.”**
- This is a conditional VISUAL performance notification; account for it in the code alongside the **Skeleton Preview** toggle/related performance notices.
- **Skeleton Preview stays unchanged.** Its existing toggle remains in place. If the Skeleton Preview feature is enabled and a relevant performance notice applies, show the notice without redesigning the preview.
- Do not show the general warning permanently. Display it only when its applicable visual settings/combination are enabled. The exact trigger threshold for “multiple visual effects” should be decided during implementation rather than silently assumed.

## Collapsible sections and layout
- Wherever VISUAL groups are placed in the finalized layout, every group has a disclosure arrow: **▶ collapsed / ▼ expanded**.
- Collapsing hides controls and any inline notices within the group; it **does not** disable the feature, change settings, or erase saved values.
- Default compact presentation may show only section headings until opened.
- Color pickers are separately expandable within their group.
- Collapsed and hidden elements consume **no layout space**.

## Conditional notifications — application-wide rule
- Warnings, FPS/performance notes, and setting-specific notifications appear **only when their corresponding setting is toggled ON** and the relevant warning condition applies.
- Turning a setting OFF removes its associated notification immediately.
- Turning the setting ON shows its relevant notice; no placeholder space is reserved when hidden.
- A collapsed section hides its own inline notices visually without changing the underlying enabled state.
- This behavior applies across Precision AI, including Skeleton Preview-related notifications, not only VISUAL.
- Showing or hiding notices must never reset or change saved configurations.
- If multiple enabled effects trigger the same general warning, show one nonduplicated warning rather than repeated copies.

## Related setting placement — do not misfile
- **Fortnite Build Filter Sensitivity** is an adjustable slider/numeric control in **AIM**, not VISUAL.
- **Fortnite Build Filter** ON/OFF toggle is in **EXTRA**, not VISUAL.
- The user specifically requested that these remain separate and that this distinction not be forgotten.

## Implementation acceptance checks
1. All four VISUAL groups expand/collapse independently wherever placed in the approved layout.
2. Each section's values persist after collapsing and reopening.
3. All three color pickers expand/collapse without overcrowding the panel.
4. Target Boxes and Target Tracers warnings appear only when their corresponding toggles are ON.
5. The general warning uses exactly: **“Enabling multiple visual effects may reduce FPS.”** and is not permanently visible.
6. Skeleton Preview remains visually unchanged; its toggle and any relevant conditional notification logic are preserved.
7. Hidden notifications consume no space and do not alter saved settings.
8. Fortnite Build Filter Sensitivity remains in AIM; Fortnite Build Filter toggle remains in EXTRA.
9. All ON/OFF checkboxes are implemented as toggle switches; dropdowns, sliders, numeric inputs, and color pickers retain their proper control types.
10. Activation controls and appearance/selection controls follow the agreed left/right division once exact placement is finalized.
11. No unrelated UI changes are made.

## Reference materials
- The user's Precision AI base UI image with VISUAL selected and the existing Skeleton Preview.
- Three user-supplied screenshots of FOV Circle, Target Boxes, Target Tracers, disclosure arrows, color pickers, and inline performance notes.
