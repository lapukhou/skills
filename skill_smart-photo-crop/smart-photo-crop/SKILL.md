---
name: smart-photo-crop
description: Smart crop photos to a target aspect ratio while keeping people in frame using face/body detection. Use this skill whenever the user asks to crop photos, smart crop images, resize images to an aspect ratio (like 9x16, 10x15, 4x5, 1x1, 16x9), prepare photos for social media or stories, or batch crop a folder of images. Also trigger when the user mentions cropping with terms like "reels format", "story format", "portrait crop", or "landscape crop" — these all imply aspect-ratio cropping.
---

# Smart Photo Crop

Crop photos to a target aspect ratio using professional photography composition principles. Keeps all people in frame, respects headroom, applies rule-of-thirds positioning, and preserves visual balance. Handles single images and entire folders.

## What you need

- **A folder path or image path** from the user
- **A target aspect ratio** expressed as WxH (e.g., `9x16`, `10x15`, `4x5`, `16x9`, `1x1`)

If the user doesn't specify an aspect ratio, ask them. Common use cases:
- `9x16` — Instagram/TikTok stories and reels
- `4x5` — Instagram portrait posts
- `1x1` — Instagram square posts
- `16x9` — YouTube thumbnails, landscape video
- `10x15` — Standard photo prints

## Step 1: Set up dependencies

Check for OpenCV and Pillow. Install if missing:

```python
python3 -c "import cv2; from PIL import Image; print('ok')"
```

If that fails:
```bash
pip3 install opencv-python-headless Pillow --quiet --break-system-packages
```

## Step 2: Inspect the input

List the folder contents and read image dimensions to understand what you're working with.

```python
from PIL import Image
import os

folder = "<user_folder>"
for f in sorted(os.listdir(folder)):
    if f.lower().endswith(('.jpg', '.jpeg', '.png')):
        img = Image.open(os.path.join(folder, f))
        print(f'{f}: {img.size[0]}x{img.size[1]}')
```

## Step 3: Smart crop all images

Write and run a **single Python script** that processes every image. The output folder is `cropped_{W}x{H}` inside the source folder. The script must implement all the logic below.

### 3a. EXIF orientation handling

Always apply EXIF orientation before cropping. Photos from phones are often stored rotated with an EXIF tag — processing the raw pixels without correcting this leads to wrong crops.

```python
from PIL import Image, ExifTags

def load_and_orient(path):
    """Load image and apply EXIF orientation so pixels match visual appearance."""
    pil_img = Image.open(path)
    try:
        exif = pil_img._getexif()
        if exif:
            for tag, value in exif.items():
                if ExifTags.TAGS.get(tag) == 'Orientation':
                    if value == 3:
                        pil_img = pil_img.rotate(180, expand=True)
                    elif value == 6:
                        pil_img = pil_img.rotate(270, expand=True)
                    elif value == 8:
                        pil_img = pil_img.rotate(90, expand=True)
                    break
    except (AttributeError, KeyError):
        pass
    return np.array(pil_img)[:, :, ::-1]  # RGB -> BGR for OpenCV
```

### 3b. Crop dimension calculation

Given the target aspect ratio `W:H` and an image of size `(img_w, img_h)`:

```python
target_ratio = W / H  # width / height

# Try fitting by height first (keep full height, crop width)
crop_w = int(img_h * target_ratio)
crop_h = img_h

# If that's too wide, fit by width instead (keep full width, crop height)
if crop_w > img_w:
    crop_h = int(img_w / target_ratio)
    crop_w = img_w
```

### 3c. Subject detection

Use OpenCV's Haar cascade classifiers to find people. Run ALL detectors and merge results (not stop at first hit) — a photo may have both frontal and profile faces:

1. **Frontal face** — `haarcascade_frontalface_default.xml` with `scaleFactor=1.1, minNeighbors=5, minSize=(50,50)`
2. **Profile face** — `haarcascade_profileface.xml` with same params
3. **Upper body** — `haarcascade_upperbody.xml` with `scaleFactor=1.1, minNeighbors=3, minSize=(80,80)`

Merge all detections and suppress duplicates: if two detections overlap by more than 50% (IoU), keep the larger one.

```python
def compute_iou(a, b):
    """Intersection over union of two (x, y, w, h) rects."""
    ax1, ay1, ax2, ay2 = a[0], a[1], a[0]+a[2], a[1]+a[3]
    bx1, by1, bx2, by2 = b[0], b[1], b[0]+b[2], b[1]+b[3]
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2-ix1) * max(0, iy2-iy1)
    union = a[2]*a[3] + b[2]*b[3] - inter
    return inter / union if union > 0 else 0

def merge_detections(all_dets):
    """Remove overlapping detections, keeping the larger one."""
    merged = []
    for d in sorted(all_dets, key=lambda r: r[2]*r[3], reverse=True):
        if not any(compute_iou(d, m) > 0.5 for m in merged):
            merged.append(d)
    return merged
```

### 3d. Composition-aware crop positioning (core logic)

This is where professional photography principles apply. The crop position depends on what's in the image.

#### Professional composition principles

1. **Rule of thirds**: Place key subjects at 1/3 or 2/3 positions, not dead center. A centered subject feels static; offset subjects create visual energy.

2. **Headroom**: Leave breathing room above the topmost head — approximately 10-15% of the face height. Too much headroom wastes the frame; too little feels claustrophobic.

3. **Foot room / ground anchor**: When full bodies are visible, never crop at the feet. Include ground beneath them so the subject feels grounded, not floating.

4. **Avoid bad crop lines**: Never crop at joints — ankles, knees, wrists, elbows, neck. If the crop must cut through a person, cut mid-thigh or mid-torso. When trimming height, prefer to crop from the bottom (legs) rather than the top (head).

5. **Lead room**: When a single face is turned or the subject group is asymmetric, leave more space on the side they face. This gives the composition "room to breathe" in the direction of attention.

6. **Vertical golden ratio**: For single subjects, position the face at roughly the upper-third intersection (~1/3 from top). This is the natural eye-landing point.

7. **Group balance**: For groups, keep the crop centered on the group — cutting equal space from both sides preserves symmetry. Shift only if the group is off-center in the original.

#### Implementation

```python
GOLDEN = 0.382  # golden ratio complement (1 - 0.618)

def compute_crop_position(detections, faces, img_w, img_h, crop_w, crop_h):
    """
    Compute (x_start, y_start) for the crop window using composition rules.

    Args:
        detections: list of (x, y, w, h) for all detected subjects (merged)
        faces: list of (x, y, w, h) for face-only detections
        img_w, img_h: original image dimensions
        crop_w, crop_h: target crop dimensions
    """
    # Bounding box of ALL subjects
    all_left = min(x for (x, y, w, h) in detections)
    all_right = max(x + w for (x, y, w, h) in detections)
    all_top = min(y for (x, y, w, h) in detections)
    all_bottom = max(y + h for (x, y, w, h) in detections)

    subject_w = all_right - all_left
    subject_h = all_bottom - all_top
    n_subjects = len(detections)

    # --- Headroom: add ~15% of average face height above topmost detection ---
    if faces:
        avg_face_h = sum(h for (_, _, _, h) in faces) / len(faces)
        headroom = int(avg_face_h * 0.15)
    else:
        headroom = int(subject_h * 0.08)

    # Padded subject region (what MUST be inside the crop)
    pad_left = max(0, all_left - int(subject_w * 0.10))
    pad_right = min(img_w, all_right + int(subject_w * 0.10))
    pad_top = max(0, all_top - headroom)
    pad_bottom = min(img_h, all_bottom + int(subject_h * 0.05))  # small foot margin

    # --- Determine focus point using composition rules ---

    if n_subjects == 1 and faces:
        # SINGLE SUBJECT: rule-of-thirds / golden ratio placement
        face = faces[0]
        face_cx = face[0] + face[2] / 2
        face_cy = face[1] + face[3] / 2

        # Place face at upper-third vertically (golden ratio point)
        # target_face_y = crop region's GOLDEN point from top
        y_start = int(face_cy - crop_h * GOLDEN)

        # Horizontally: slight rule-of-thirds offset
        # Determine which third the face is closer to and lean into it
        face_rel_x = face_cx / img_w  # 0..1
        if face_rel_x < 0.4:
            # Subject is left-ish — place at left third
            x_start = int(face_cx - crop_w * (1/3))
        elif face_rel_x > 0.6:
            # Subject is right-ish — place at right third
            x_start = int(face_cx - crop_w * (2/3))
        else:
            # Subject is near center — keep centered (don't force offset)
            x_start = int(face_cx - crop_w / 2)

    elif n_subjects <= 3 and faces:
        # SMALL GROUP (2-3): center on group, apply golden ratio vertically
        group_cx = (all_left + all_right) / 2
        face_top = min(y for (_, y, _, _) in faces)
        face_cy = face_top + avg_face_h / 2

        # Faces at golden ratio point from top
        y_start = int(face_cy - crop_h * GOLDEN)
        # Center horizontally on the group
        x_start = int(group_cx - crop_w / 2)

    else:
        # LARGE GROUP (4+): center on group both ways, prioritize fitting everyone
        group_cx = (all_left + all_right) / 2
        group_cy = (all_top + all_bottom) / 2

        x_start = int(group_cx - crop_w / 2)
        y_start = int(group_cy - crop_h / 2)

        # Bias slightly upward so heads aren't at the very top
        y_start -= int(crop_h * 0.05)

    # --- Constraint: crop MUST contain the padded subject region ---
    # Shift crop window if any subject would be cut off
    if x_start > pad_left:
        x_start = pad_left
    if x_start + crop_w < pad_right:
        x_start = pad_right - crop_w
    if y_start > pad_top:
        y_start = pad_top
    if y_start + crop_h < pad_bottom:
        y_start = pad_bottom - crop_h

    # --- Bad crop line avoidance ---
    # If we're cropping height (crop_h < img_h) and subjects are full-body,
    # prefer trimming from bottom. Check if the bottom of detections is well
    # above the image bottom (indicating full body is visible).
    if crop_h < img_h and all_bottom < img_h * 0.85:
        # Full body likely visible — don't crop feet, trim from below
        max_y = all_bottom + int(subject_h * 0.15)  # small margin below feet
        if y_start + crop_h > max_y and max_y >= crop_h:
            # We have room to shift crop up to avoid cutting legs
            y_start = max(0, max_y - crop_h)

    # --- Clamp to image bounds ---
    x_start = max(0, min(x_start, img_w - crop_w))
    y_start = max(0, min(y_start, img_h - crop_h))

    return x_start, y_start
```

### 3e. Saliency fallback (no people detected)

When no faces or bodies are found, use edge-detection saliency with a **center-biased + lower-third-biased** weight. Landscapes and objects tend to have their visual anchor in the lower third, not dead center.

```python
def saliency_crop_position(gray, img_w, img_h, crop_w, crop_h):
    """Find the visual center of gravity using edge saliency."""
    lap = np.abs(cv2.Laplacian(gray.astype(np.float64), cv2.CV_64F))
    yy, xx = np.mgrid[0:img_h, 0:img_w]

    # Weight: favor center horizontally, favor upper-to-mid vertically
    # This keeps horizons on the lower third and skies from dominating
    cx_norm = (xx - img_w / 2) / (img_w / 2)
    cy_norm = (yy - img_h / 2) / (img_h / 2)
    weight = 1.0 - 0.3 * np.sqrt(cx_norm**2 + cy_norm**2)

    # Boost weight in the central 60% of the image (where subjects usually are)
    central_mask = (np.abs(cx_norm) < 0.6) & (np.abs(cy_norm) < 0.6)
    weight[central_mask] *= 1.3

    saliency = lap * weight
    total = saliency.sum()
    if total > 0:
        focus_x = (saliency * xx).sum() / total
        focus_y = (saliency * yy).sum() / total
    else:
        focus_x, focus_y = img_w / 2, img_h / 2

    x_start = int(focus_x - crop_w / 2)
    y_start = int(focus_y - crop_h / 2)

    # Clamp
    x_start = max(0, min(x_start, img_w - crop_w))
    y_start = max(0, min(y_start, img_h - crop_h))

    return x_start, y_start
```

### 3f. Crop quality check (composition score)

After computing the crop position, run a quick sanity check to detect obviously bad results. If any subject's face is within 5% of the crop edge, flag it and shift the crop inward.

```python
def refine_crop(x_start, y_start, crop_w, crop_h, faces, img_w, img_h):
    """Nudge crop if any face is dangerously close to an edge."""
    margin_x = int(crop_w * 0.05)
    margin_y = int(crop_h * 0.05)

    for (fx, fy, fw, fh) in faces:
        # Face too close to left edge
        if fx < x_start + margin_x:
            x_start = max(0, fx - margin_x)
        # Face too close to right edge
        if fx + fw > x_start + crop_w - margin_x:
            x_start = min(img_w - crop_w, fx + fw - crop_w + margin_x)
        # Face too close to top
        if fy < y_start + margin_y:
            y_start = max(0, fy - margin_y)
        # Face too close to bottom
        if fy + fh > y_start + crop_h - margin_y:
            y_start = min(img_h - crop_h, fy + fh - crop_h + margin_y)

    return max(0, min(x_start, img_w - crop_w)), max(0, min(y_start, img_h - crop_h))
```

### 3g. Final crop and save

Use Pillow for saving to preserve EXIF metadata from the original file:

```python
from PIL import Image

# Crop with OpenCV (numpy array slicing)
cropped = img[y_start:y_start+crop_h, x_start:x_start+crop_w]

# Save with Pillow to preserve EXIF
cropped_pil = Image.fromarray(cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB))

# Copy EXIF from original (strip orientation tag since we already applied it)
original_pil = Image.open(original_path)
exif_data = original_pil.info.get('exif')
if exif_data:
    cropped_pil.save(out_path, 'JPEG', quality=95, exif=exif_data)
else:
    cropped_pil.save(out_path, 'JPEG', quality=95)
```

Print a summary line per image:
```
IMG_1299.JPG: 1536x2048 -> 1152x2048 | 3 faces | rule-of-thirds | offset=(192, 0)
```

## Step 4: Visual verification

After cropping, use the Read tool to visually inspect 2-3 of the cropped images — prioritize:

1. Images with the **most detected faces** (highest risk of cutting someone)
2. Images where faces were near crop edges
3. At least one **saliency-only** image if any exist

Evaluate each inspected image like a professional photographer:

- **All people fully in frame?** No cut-off heads, arms, or feet
- **Proper headroom?** Not too much sky above heads, not too tight
- **Visual balance?** Subject(s) positioned naturally, not awkwardly jammed against an edge
- **No bad crop lines?** Not cutting at joints (knees, ankles, wrists)
- **Breathing room?** Subjects have space around them, not claustrophobic

If any image has problems, recrop just that image with an adjusted offset and re-verify. Tell the user which images you re-adjusted and why.

## Step 5: Report results

Tell the user:
- How many images were cropped
- The output folder location
- Per-image summary: detection method, number of subjects, composition strategy used
- Any images that needed manual re-adjustment and what was fixed
