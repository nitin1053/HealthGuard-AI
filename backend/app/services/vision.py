import io
from PIL import Image
import torch
from torchvision import transforms, models
import os

# Try to load a fine-tuned food classifier (resnet18) at models/food_classifier.pth
MODEL_PATH = "models/food_classifier.pth"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

_transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

def _load_custom_model():
    if os.path.exists(MODEL_PATH):
        m = models.resnet18(pretrained=False)
        m.fc = torch.nn.Linear(m.fc.in_features, 2)
        m.load_state_dict(torch.load(MODEL_PATH, map_location=device))
        m.to(device)
        m.eval()
        return m
    return None

_model = _load_custom_model()

# If no custom model, we fallback to CLIP zero-shot using transformers if available
_clip_available = False
_clip_processor = None
_clip_model = None
try:
    from transformers import CLIPProcessor, CLIPModel
    _clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    _clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(device)
    _clip_available = True
except Exception:
    _clip_available = False

def analyze_image(image_bytes: bytes):
    """
    Returns dict: {"label": "food"|"non-food", "confidence": float, "notes": "..."}
    """
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception as e:
        return {"error": f"bad image: {e}"}

    # 1) If custom classifier exists, use it
    if _model is not None:
        x = _transform(img).unsqueeze(0).to(device)
        with torch.no_grad():
            out = _model(x)
            probs = torch.softmax(out, dim=1).cpu().numpy()[0]
            cls = int(probs.argmax())
            label = "food" if cls==1 else "non-food"
            return {"label": label, "confidence": float(probs.max()), "method": "resnet_finetuned"}

    # 2) Else if CLIP available, do simple text-similarity against labels
    if _clip_available:
        try:
            inputs = _clip_processor(text=["a photo of food", "a photo of non-food"], images=img, return_tensors="pt", padding=True).to(device)
            with torch.no_grad():
                outputs = _clip_model(**inputs)
                logits_per_image = outputs.logits_per_image
                probs = logits_per_image.softmax(dim=1).cpu().numpy()[0]
                idx = int(probs.argmax())
                label = "food" if idx==0 else "non-food"  # watch ordering: text order
                return {"label": label, "confidence": float(probs.max()), "method": "clip_zero_shot"}
        except Exception as e:
            pass

    # 3) final fallback: naive heuristics using image average color or size
    w,h = img.size
    avg_color = sum(img.resize((1,1)).getpixel((0,0))) / 3.0
    label = "food" if avg_color > 100 else "non-food"
    return {"label": label, "confidence": 0.5, "method": "heuristic_avg_color"}
