#!/usr/bin/env python3
"""
批量更新 Hugo 博客文章的 frontmatter：
1. 统一 date 格式为 YYYY-MM-DD
2. 添加 tags 和 description
"""
import re
import os
import yaml
from pathlib import Path

# 标签映射规则
TAG_RULES = {
    # 技术栈标签
    'java': 'Java', 'hashmap': 'HashMap', 'arraylist': 'ArrayList', 'linkedlist': 'LinkedList',
    'jvm': 'JVM', 'synchronized': 'synchronized', 'collections': 'Collections',
    'android': 'Android', 'retrofit': 'Retrofit', 'rxjava': 'RxJava', 'gson': 'Gson',
    'glide': 'Glide', 'dagger': 'Dagger', 'hilt': 'Hilt', 'room': 'Room',
    'k8s': 'K8s', 'kubernetes': 'K8s', 'docker': 'Docker', 'jenkins': 'Jenkins',
    'mysql': 'MySQL', 'dubbo': 'Dubbo', 'zipkin': 'Zipkin',
    'python': 'Python', 'scrapy': 'Scrapy', 'pylint': 'Pylint',
    'git': 'Git', 'gitlab': 'GitLab', 'gitea': 'Gitea',
    'hugo': 'Hugo', 'hexo': 'Hexo', 'typora': 'Typora',
    'tensorflow': 'TensorFlow', 'keras': 'Keras', 'pytorch': 'PyTorch',
    'ffmpeg': 'FFmpeg', 'latex': 'LaTeX', 'vscode': 'VSCode',
    'linux': 'Linux', 'ubuntu': 'Ubuntu', 'nfs': 'NFS',
    'xgboost': 'XGBoost', 'lightgbm': 'LightGBM', 'gbdt': 'GBDT',
    'breakpad': 'Breakpad', 'ejabberd': 'Ejabberd', 'xmpp': 'XMPP',
    'seafile': 'Seafile', 'chevereto': 'Chevereto',
    'aidl': 'AIDL', 'camera2': 'Camera2', 'bundles': 'Bundles',
    'snackbar': 'Snackbar', 'bottomsheet': 'BottomSheet', 'saf': 'SAF',
    'menu': 'Android Menu', 'push': '消息推送',
    'rnn': 'RNN', 'cnn': 'CNN', 'gan': 'GAN', 'wgan': 'WGAN', 'lsgan': 'LSGAN',
    'dcgan': 'DCGAN', 'segan': 'SEGAN', 'rbm': 'RBM', 'dbn': 'DBN',
    'autoencoder': 'AutoEncoder', 'vae': 'VAE',
    'speech': '语音识别', 'asr': '语音识别',
    'mfcc': 'MFCC', 'gmm': 'GMM', 'hmm': 'HMM', 'dnn': 'DNN',
    'svm': 'SVM', 'decision-tree': '决策树', 'bayes': '朴素贝叶斯',
    'clustering': '聚类', 'dimensionality-reduction': '降维',
    'regularization': '正则化', 'optimizers': '优化器',
    'loss-function': '损失函数', 'activation-function': '激活函数',
    'ensemble': '集成学习', 'model-evaluation': '模型评估',
    'linear-model': '线性模型', 'factor-model': '因子模型',
    'representation-learning': '表示学习', 'structured-probability': '结构化概率',
    'datasets': '数据集', 'practical': '实践',
    'code': '代码', 'source': '源码',
    'interview': '面试', 'questions': '面试题',
    'env': '环境配置', 'mac': 'macOS',
    'chevereto': '图床',
}

# 概念标签
CONCEPT_TAGS = {
    '源码分析': ['hashmap', 'arraylist', 'linkedlist', 'jvm', 'synchronized', 'collections', 'source', 'code'],
    '深度学习': ['neural', 'deep', 'learning', 'dl_', 'cnn', 'rnn', 'gan', 'autoencoder', 'rbm', 'dbn', 'vae', 'dnn', 'speech', 'asr'],
    '机器学习': ['machine', 'learning', 'ml', 'svm', 'bayes', 'clustering', 'ensemble', 'tree', 'xgboost', 'gbdt', 'lightgbm', 'linear-model', 'factor-model'],
    '工具': ['git', 'docker', 'jenkins', 'k8s', 'ffmpeg', 'pylint', 'vscode', 'latex', 'typora', 'chevereto', 'seafile', 'mysql', 'zipkin', 'dubbo', 'breakpad'],
    '教程': ['install', 'setup', '配置', 'env', 'mac'],
    'Android': ['retrofit', 'rxjava', 'gson', 'glide', 'dagger', 'hilt', 'room', 'aidl', 'camera2', 'snackbar', 'bottomsheet', 'saf', 'android'],
    '框架': ['hugo', 'hexo', 'scrapy', 'ejabberd', 'xmpp'],
    '模型': ['model', 'evaluation', 'loss', 'optimizer', 'activation', 'regularization', 'practical'],
}


def normalize_date(date_str):
    """将日期统一为 YYYY-MM-DD 格式"""
    if not date_str:
        return None

    # 移除引号
    date_str = date_str.strip().strip('"\'')
    # 匹配 YYYY-MM-DD 或 YYYY-MM-DDTHH:MM:SS+08:00 等格式
    match = re.match(r'^(\d{4})-(\d{2})-(\d{2})', date_str)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
    return None


def extract_description(content_lines):
    """从内容中提取 description"""
    desc_parts = []
    for line in content_lines:
        line = line.strip()
        if not line or line.startswith('#') or line.startswith('---') or line.startswith('```') or line.startswith('>'):
            continue
        # 过滤无意义的短行
        if len(line) < 10:
            continue
        # 移除 Markdown 图片和链接
        line = re.sub(r'!\[.*?\]\(.*?\)', '', line)
        line = re.sub(r'\[.*?\]\(.*?\)', '', line)
        # 移除 HTML 标签
        line = re.sub(r'<[^>]+>', '', line)
        line = line.strip('*_ `')
        if line:
            desc_parts.append(line)
            if len(' '.join(desc_parts)) > 100:
                break

    desc = ' '.join(desc_parts)[:200].strip()
    # 移除末尾标点
    desc = re.sub(r'[,\.\!\。\，\!\？\?]+$', '', desc)
    return desc if desc else None


def infer_tags(filename, content):
    """基于文件名和内容推断标签"""
    tags = set()
    filename_lower = filename.lower()
    content_lower = content.lower()

    # 从文件名推断
    for key, tag in TAG_RULES.items():
        if key in filename_lower:
            tags.add(tag)

    # 从内容推断概念标签
    for concept, keywords in CONCEPT_TAGS.items():
        for kw in keywords:
            if kw in content_lower or kw in filename_lower:
                tags.add(concept)
                break

    # 去掉重复和无意义的
    return sorted(list(tags))


def process_file(filepath):
    """处理单个文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 解析 frontmatter
    match = re.match(r'^---\n(.*?)\n---\n(.*)$', content, re.DOTALL)
    if not match:
        print(f"  [跳过] 无法解析 frontmatter: {filepath}")
        return False

    frontmatter_text = match.group(1)
    body = match.group(2)
    body_lines = body.split('\n')

    # 解析 YAML
    try:
        frontmatter = yaml.safe_load(frontmatter_text) or {}
    except:
        print(f"  [跳过] YAML 解析失败: {filepath}")
        return False

    modified = False

    # 1. 统一 date 格式
    if 'date' in frontmatter:
        original_date = str(frontmatter['date'])
        new_date = normalize_date(original_date)
        if new_date and original_date != new_date:
            frontmatter['date'] = new_date
            modified = True

    # 跳过草稿
    if frontmatter.get('draft') == True:
        print(f"  [跳过] 草稿: {filepath}")
        return False

    # 使用父目录名作为文件名推断依据
    dirname = filepath.parent.name  # e.g., "java-hashmap" from "/dev/java-hashmap/index.md"

    # 2. 添加/更新 tags
    tags = infer_tags(dirname, body)
    if tags:
        frontmatter['tags'] = tags
        modified = True

    # 3. 添加 description
    if 'description' not in frontmatter or not frontmatter.get('description'):
        desc = extract_description(body_lines)
        if desc:
            frontmatter['description'] = desc
            modified = True

    if modified:
        # 重建 frontmatter
        new_frontmatter = yaml.dump(frontmatter, allow_unicode=True, default_flow_style=False, sort_keys=False).strip()
        new_content = f"---\n{new_frontmatter}\n---\n{body}"

        # 写回文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    return False


def main():
    base_path = Path('/Users/mac/Dev/Docs/notes/content')
    files_to_process = []

    for md_file in base_path.rglob('*.md'):
        # 跳过 _index.md
        if '_index' in md_file.name:
            continue
        files_to_process.append(md_file)

    print(f"找到 {len(files_to_process)} 个文件需要处理\n")

    modified_count = 0
    for filepath in sorted(files_to_process):
        result = process_file(filepath)
        status = "[更新]" if result else "[无需修改]"
        rel_path = filepath.relative_to(base_path)
        print(f"{status} {rel_path}")
        if result:
            modified_count += 1

    print(f"\n完成！共处理 {len(files_to_process)} 个文件，更新了 {modified_count} 个。")


if __name__ == '__main__':
    main()
