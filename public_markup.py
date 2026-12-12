"""Small inert HTML tree for public game-data pages (no scripts executed)."""
from html.parser import HTMLParser
import re
class Node:
    def __init__(self,tag='',attrs=()):self.tag=tag;self.attrs=dict(attrs);self.children=[]
    def all(self,tag=None):
        for child in self.children:
            if isinstance(child,Node):
                if tag is None or child.tag==tag:yield child
                yield from child.all(tag)
    def text(self,skip=()):
        def parts(node):
            for child in node.children:
                if isinstance(child,str):yield child
                elif child.tag not in skip:yield from parts(child)
        return re.sub(r'\s+',' ',' '.join(parts(self))).strip()
    def first(self,tag=None,**attrs):return next((n for n in self.all(tag) if all(n.attrs.get(k)==v for k,v in attrs.items())),None)
    def has(self,kind):return kind in self.attrs.get('class','').split()
class Tree(HTMLParser):
    VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(self,html):
        super().__init__(convert_charrefs=True);self.root=Node();self.stack=[self.root];self.feed(html)
    def handle_starttag(self,tag,attrs):
        node=Node(tag,attrs);self.stack[-1].children.append(node)
        if tag not in self.VOID:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs);self.handle_endtag(tag)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==tag:self.stack=self.stack[:i];break
    def handle_data(self,data):self.stack[-1].children.append(data)
def cells(row):return [child for child in row.children if isinstance(child,Node) and child.tag in ('td','th')]
def number(text,default=None):
    match=re.fullmatch(r'([+-]?[0-9][0-9,]*)(?:\s+mesos)?',text.strip())
    return int(match[1].replace(',','')) if match else default
