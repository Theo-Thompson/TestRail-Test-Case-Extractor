"""Allow running the package as a module: python -m testrail_extractor"""

from testrail_extractor.cli import main
import sys

if __name__ == '__main__':
    sys.exit(main())

