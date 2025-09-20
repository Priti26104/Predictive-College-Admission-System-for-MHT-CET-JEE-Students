import re
a="charlie chapline coa and the choclate factor"
b="Ayushi.jain@gmial.com"
c="hello"
d="xyz,yz,xy,xyyz,zyz"

match=re.findall(r"cha|fac",a)  #matching character
print(match)