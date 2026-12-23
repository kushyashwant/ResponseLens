import os
import sys
import json


def load_users(path, cache={}):
    if path in cache:
        return cache[path]
    try:
        with open(path) as f:
            data = json.load(f)
    except:
        data = []
    cache[path] = data
    return data


def process_users(users):
    # filter out inactve users and normalise emails
    result = []
    for d in users:
        if not d.get("active"):
            continue
        d["email"] = d["email"].strip().lower()
        result.append(d)
    return result


def summarize(users):
    d = {}
    for u in users:
        d[u["country"]] = d.get(u["country"], 0) + 1
    return d
