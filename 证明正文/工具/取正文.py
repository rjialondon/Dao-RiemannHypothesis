#!/usr/bin/env python3
"""从本仓 Release 补收完整压缩正文，逐件核对长度和 SHA；不执行证明。"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
    return h.hexdigest()

def receive(root,item,show_only=False):
    target=(root/item['path']).resolve()
    if not target.is_relative_to(root):raise ValueError('清单路径越界')
    url=item.get('download_url',item.get('url'))
    if not url or not url.startswith('https://'):raise ValueError('只接受来源锁中的 HTTPS URL')
    if show_only:
        print(item['path'],item['bytes'],url);return
    if target.exists():
        if target.stat().st_size==item['bytes'] and digest(target)==item['sha256']:
            print('已有且摘要吻合：',item['path']);return
        raise ValueError('已有文件与清单不合，保留原件、不覆盖：'+item['path'])
    target.parent.mkdir(parents=True,exist_ok=True)
    partial=target.with_name(target.name+'.part')
    if partial.exists():raise ValueError('存在未完下载，请先检查：'+str(partial))
    print('下载：',item['path'],flush=True)
    subprocess.run(['curl','--fail','--location','--show-error','--silent',
                    '--proto','=https','--proto-redir','=https',
                    '--connect-timeout','30','--max-time','1800',
                    url,'-o',str(partial)],check=True)
    if partial.stat().st_size!=item['bytes'] or digest(partial)!=item['sha256']:
        raise ValueError('下载件摘要或长度不合，保留 .part、不安装：'+item['path'])
    partial.rename(target)
    print('收存并核对通过：',item['path'])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--根',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--仅看',action='store_true')
    parser.add_argument('--补来源证据',action='store_true',help='另从原来源补收初次核收清单中的17件页面/摘要/日志')
    args=parser.parse_args()
    root=args.根.resolve()
    publication=json.loads((root/'发布索引.json').read_text())
    for item in publication['exports']:receive(root,item,args.仅看)
    if args.补来源证据:
        lock=json.loads((root/'来源锁.json').read_text())
        for item in lock['local_support_files']:receive(root,item,args.仅看)
    print('此工具只收件验摘要；数学核验另见本机复核回单。')

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        print('未完成：'+str(exc),file=sys.stderr);raise SystemExit(1)
