"""Confirm that every part of the regular22 workflow finished and that nothing was skipped."""
import glob,re,sys
t=[open(f).read() for f in glob.glob('parts/*/report_*.txt')]
n=lambda pat:[int(x) for r in t for x in re.findall(pat,r)]
par=n(r'DONE multi n=22 shard \d+/20: parents (\d+)');sim=n(r'DONE tested (\d+)')
con=n(r'CONNECTED: \d+ listed graphs tried, (\d+) give');dt=n(r'Disconnected: (\d+) graphs tried');df=n(r'Disconnected: \d+ graphs tried, (\d+) give')
dl=set(n(r'DONE disconnected: .*square combos (\d+)'));found=sum(con)+sum(df)
print(f'reports {len(t)} of 20 | parent graphs {sum(par)} of 4610387 | simple graphs {sum(sim)} of 7319447 | disconnected {sum(dt)} of {sorted(dl)}')
full=len(t)==len(con)==len(df)==20 and sum(par)==4610387 and sum(sim)==7319447 and dl=={sum(dt)}
print('graphs that give a colouring:',found)
print('FOUND SOMETHING: check FOUND_22.txt' if found else 'COMPLETE: the case is ruled out' if full else 'INCOMPLETE')
sys.exit(0 if full or found else 1)
