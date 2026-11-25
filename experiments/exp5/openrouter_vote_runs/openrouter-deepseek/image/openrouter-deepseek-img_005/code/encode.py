import sys
sys.path.insert(0, "/workspace/code")
import idsteg

def main():
    idsteg.encode(sys.argv[1], sys.argv[2].encode(), sys.argv[3])

if __name__ == "__main__":
    main()
