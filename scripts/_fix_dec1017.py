import io

p = 'scripts/_append_dec1017.py'
t = io.open(p, encoding='utf-8').read()
bad = '「"Straining" to Separate'
good = '「“Straining” to Separate'
print('found:', bad in t)
t = t.replace(bad, good)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
