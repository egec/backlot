cd /home/claude/work
cat files.txt | xargs -P2 -n1 python3 run_all.py 2>&1 | grep -E "^==|\?\?|!!|selector|delivery|chip" 
python3 post.py
