import sys
sys.path.insert(0, "/workspace/code")
import idsteg

def main():
    sys.stdout.write(idsteg.extract(sys.argv[1]).decode() + "\n")

if __name__ == "__main__":
    main()
