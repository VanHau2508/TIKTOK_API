"""
Test PhoBERT cho phân tích text tiếng Việt - Fixed version
"""
from transformers import AutoModel, AutoTokenizer
import torch
import sys

def test_phobert():
    print("="*60, flush=True)
    print("🧠 TEST PHOBERT - NLP for Vietnamese", flush=True)
    print("="*60 + "\n", flush=True)
    
    print("📚 Loading PhoBERT model...", flush=True)
    print("   (First time may take 1-2 minutes to download ~400MB)", flush=True)
    
    try:
        # Load PhoBERT
        tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-base")
        print("   ✅ Tokenizer loaded", flush=True)
        
        phobert = AutoModel.from_pretrained("vinai/phobert-base")
        print("   ✅ Model loaded!\n", flush=True)
        
    except Exception as e:
        print(f"❌ Failed to load model: {e}", flush=True)
        sys.exit(1)
    
    # Test samples - fashion related Vietnamese text
    samples = [
        "Bộ outfit này đẹp quá! Mình rất thích phong cách này",
        "Váy này không đẹp lắm, chất liệu kém",
        "Set đồ công sở thanh lịch, phù hợp đi làm",
        "Quần jean rách này style streetwear cực chất",
        "Áo croptop này xinh nhưng hơi ngắn"
    ]
    
    print("🧪 Testing with fashion-related Vietnamese texts:", flush=True)
    print("="*60 + "\n", flush=True)
    
    for i, text in enumerate(samples, 1):
        print(f"📝 Sample {i}/{len(samples)}: {text}", flush=True)
        
        try:
            # Tokenize
            inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True)
            
            # Get embeddings
            with torch.no_grad():
                outputs = phobert(**inputs)
                embeddings = outputs.last_hidden_state
            
            print(f"   ✅ Tokens: {len(inputs['input_ids'][0])}", flush=True)
            print(f"   ✅ Embedding shape: {embeddings.shape}", flush=True)
            print(f"   ✅ Vector preview: {embeddings[0][0][:3].tolist()}", flush=True)
            print(flush=True)
            
        except Exception as e:
            print(f"   ❌ Error: {e}", flush=True)
            print(flush=True)
            continue
    
    print("="*60, flush=True)
    print("✅ PhoBERT test completed!", flush=True)
    print("\n💡 Use cases for project:", flush=True)
    print("   - Analyze video descriptions", flush=True)
    print("   - Sentiment analysis of comments", flush=True)
    print("   - Extract fashion keywords", flush=True)
    print("   - Classify fashion categories", flush=True)
    print("="*60 + "\n", flush=True)

if __name__ == "__main__":
    print("\n🚀 Starting PhoBERT test...\n", flush=True)
    test_phobert()