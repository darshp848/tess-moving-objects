cd /home/user/tess-moving-objects; L=$(wc -l < data/chain.log); H=$(git rev-parse HEAD)
for i in $(seq 56); do sleep 10; [ $(wc -l < data/chain.log) -ne $L ] && [ "$1" != nochain ] && break; if [ $((i%6)) = 0 ]; then git fetch -q; n=$(git log --format='%an' HEAD..origin/lead | grep -c darsh); [ $n -gt 0 ] && break; fi; done
git pull -q --rebase origin lead 2>/dev/null; date; git log --format='%h %cd %an %s' --date=format:%H:%M $H..HEAD; tail -n +$((L+1)) data/chain.log | cut -c1-260
