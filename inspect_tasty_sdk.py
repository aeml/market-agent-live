import inspect
from tastytrade import Session
import tastytrade

print(f"Tastytrade SDK Version: {tastytrade.__version__ if hasattr(tastytrade, '__version__') else 'Unknown'}")

print("\n--- Session.__init__ Signature ---")
try:
    print(inspect.signature(Session.__init__))
except Exception as e:
    print(f"Could not get signature: {e}")

print("\n--- Session Docstring ---")
print(Session.__doc__)

print("\n--- Session.__init__ Docstring ---")
print(Session.__init__.__doc__)

print("\n--- Checking for certification/sandbox flags ---")
# Check if there are any constants or config related to environment
print(f"Session attributes: {dir(Session)}")
