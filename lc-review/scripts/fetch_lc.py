#!/usr/bin/env python3
"""
LeetCode 题目元数据获取脚本
支持传入题目 ID 或 slug，自动识别并返回结构化元数据。
支持切换 leetcode.cn / leetcode.com（默认中国站）。

GraphQL query logic inspired by:
https://github.com/noworneverev/leetcode-api/blob/main/src/api/api.py

用法:
  python fetch_lc.py 1                    # 通过 ID 查询（默认中国站）
  python fetch_lc.py two-sum              # 通过 slug 查询
  python fetch_lc.py 1 --site com         # 使用国际站
  python fetch_lc.py --refresh            # 强制刷新本地缓存
  python fetch_lc.py --refresh --site com # 刷新国际站缓存
"""
import argparse
import sys
import os
import time
import json
import urllib.request

# API Base URL 配置
API_BASES = {
    "cn": "https://leetcode.cn",
    "com": "https://leetcode.com",
}

# 共享的 endpoint
ENDPOINTS = {
    "graphql": "/graphql/",
}

DEFAULT_SITE = "cn"
CACHE_TTL = 7 * 24 * 60 * 60  # 7天


def get_cache_file(site):
    """获取指定站点的缓存文件路径"""
    return os.path.expanduser(f"~/.leetcode_id_map_{site}.json")


def load_cache(site):
    """加载本地 ID->Slug 映射缓存"""
    cache_file = get_cache_file(site)
    if not os.path.exists(cache_file):
        return None

    try:
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if time.time() - data.get("timestamp", 0) > CACHE_TTL:
            return None
        return data.get("mapping", {})
    except Exception:
        return None


def graphql_query(query, variables, site):
    """发送 GraphQL 请求"""
    graphql_url = API_BASES[site] + ENDPOINTS["graphql"]

    data = json.dumps({
        "query": query,
        "variables": variables
    }).encode('utf-8')

    req = urllib.request.Request(graphql_url, data=data, headers={
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0'
    })

    with urllib.request.urlopen(req, timeout=15) as response:
        res_body = response.read().decode('utf-8')
        result = json.loads(res_body)
        if 'errors' in result:
            return {"error": result['errors'][0].get('message', '未知错误')}
        return result.get('data', {})


def refresh_cache(site):
    """拉取题目列表，更新本地缓存"""
    cache_file = get_cache_file(site)

    try:
        # cn 站使用 REST API（更快，单次请求）
        if site == "cn":
            api_url = API_BASES["cn"] + "/api/problems/all/"
            req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})

            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode('utf-8'))

                id_to_slug = {}
                for item in data.get('stat_status_pairs', []):
                    fid = str(item['stat']['frontend_question_id'])
                    slug = item['stat']['question__title_slug']
                    if fid and slug:
                        id_to_slug[fid] = slug
        else:
            # com 站使用 GraphQL 分页
            id_to_slug = _refresh_cache_graphql(site)

        cache_data = {
            "timestamp": time.time(),
            "mapping": id_to_slug
        }
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f)

        return id_to_slug
    except Exception as e:
        return {"error": f"刷新缓存失败: {str(e)}"}


def _refresh_cache_graphql(site):
    """通过 GraphQL 分页拉取题目列表"""
    query = """
    query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
        problemsetQuestionList: questionList(
            categorySlug: $categorySlug
            limit: $limit
            skip: $skip
            filters: $filters
        ) {
            total: totalNum
            questions: data {
                questionId
                questionFrontendId
                title
                titleSlug
                difficulty
            }
        }
    }
    """

    id_to_slug = {}
    limit_per_request = 100
    skip = 0
    total = None

    while True:
        variables = {
            "categorySlug": "",
            "limit": limit_per_request,
            "skip": skip,
            "filters": {}
        }

        data = graphql_query(query, variables, site)
        if "error" in data:
            raise Exception(data["error"])

        result = data.get('problemsetQuestionList', {})
        questions = result.get('questions', [])
        total = result.get('total', 0)

        if not questions:
            break

        for q in questions:
            fid = str(q.get('questionFrontendId', ''))
            slug = q.get('titleSlug', '')
            if fid and slug:
                id_to_slug[fid] = slug

        skip += limit_per_request
        if len(id_to_slug) >= total:
            break

        time.sleep(0.3)

    return id_to_slug


def resolve_slug(identifier, site):
    """
    解析输入参数，返回 slug
    - 纯数字 → 当作 ID，查缓存获取 slug
    - 字母-数字组合 → 当作 slug 直接返回
    """
    identifier = identifier.strip()

    if identifier.isdigit():
        mapping = load_cache(site)
        if not mapping:
            mapping = refresh_cache(site)
        if "error" in mapping:
            return mapping

        slug = mapping.get(identifier)
        if not slug:
            return {"error": f"未找到 ID={identifier} 对应的题目"}
        return {"slug": slug}

    return {"slug": identifier}


def fetch_question(slug, site):
    """获取题目元数据"""
    query = """
    query questionData($titleSlug: String!) {
        question(titleSlug: $titleSlug) {
            questionFrontendId
            title
            titleSlug
            content
            difficulty
            topicTags {
                name
            }
            hints
        }
    }
    """

    data = graphql_query(query, {"titleSlug": slug}, site)
    if "error" in data:
        return data

    q = data.get('question', {})
    if not q:
        return {"error": "未找到题目"}

    hints = q.get('hints', [])
    return {
        "id": q.get('questionFrontendId'),
        "slug": q.get('titleSlug'),
        "title": q.get('title'),
        "difficulty": q.get('difficulty'),
        "content": q.get('content', ''),
        "topics": [t['name'] for t in q.get('topicTags', [])],
        "hint": hints[0] if hints else None,
        "site": site
    }


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="LeetCode 题目元数据获取工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例:
  python fetch_lc.py 1              # 通过 ID 查询（默认中国站）
  python fetch_lc.py two-sum        # 通过 slug 查询
  python fetch_lc.py 1 --site com   # 使用国际站
  python fetch_lc.py --refresh      # 强制刷新本地缓存
"""
    )

    parser.add_argument(
        "identifier",
        nargs="?",
        help="题目 ID 或 slug（如 1, two-sum）"
    )

    parser.add_argument(
        "--site",
        choices=["cn", "com"],
        default=DEFAULT_SITE,
        help="站点选择：cn（中国站）或 com（国际站），默认 cn"
    )

    parser.add_argument(
        "--refresh",
        action="store_true",
        help="强制刷新本地缓存"
    )

    return parser.parse_args()


def main():
    args = parse_args()
    site = args.site

    # 刷新缓存
    if args.refresh:
        result = refresh_cache(site)
        if "error" in result:
            print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
            sys.exit(1)
        print(json.dumps({"status": "缓存已刷新", "site": site, "count": len(result)}))
        sys.exit(0)

    # 查询题目
    identifier = args.identifier
    if not identifier:
        print(json.dumps({
            "error": "请提供题目 ID 或 slug",
            "usage": "python fetch_lc.py <id|slug> [--site cn|com] [--refresh]"
        }))
        sys.exit(1)

    resolved = resolve_slug(identifier, site)
    if "error" in resolved:
        print(json.dumps(resolved, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    result = fetch_question(resolved["slug"], site)
    if "error" in result:
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()