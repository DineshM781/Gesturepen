
import mediapipe
import sys

print(f"Python location: {sys.executable}")
print(f"MediaPipe location: {mediapipe.__file__}")
print(f"Dir(mediapipe): {dir(mediapipe)}")

try:
    import mediapipe.solutions
    print("Import mediapipe.solutions success")
except ImportError as e:
    print(f"Import mediapipe.solutions failed: {e}")
except AttributeError as e:
    print(f"AttributeError during import: {e}")
