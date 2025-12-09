Step-by-Step Process
Edit in VSCode: Make changes to your Python/Flask files, save (Ctrl+S)

Check status: Open VSCode terminal (Ctrl+`) or Git Bash:

text
git status
Shows modified files in red.

Stage changes:

text
git add .          # Stage all changes
# OR specific file: git add app.py
Commit with descriptive message:

text
git commit -m "Fix cartoonizer edge detection algorithm"
Push to main:

text
git push origin main
