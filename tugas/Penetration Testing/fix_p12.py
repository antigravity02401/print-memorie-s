with open('buat_laporan_p12.py', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.rstrip()
if content.endswith('"'):
    content = content[:-1]
with open('buat_laporan_p12.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed. Last 100 chars:', repr(content[-100:]))
