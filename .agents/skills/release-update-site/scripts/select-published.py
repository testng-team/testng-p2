#!/usr/bin/env python3
"""Print the published site to upgrade from, relative to the update-site checkout.

Usage: select-published.py <update-site-dir> <new-site-dir>
"""
import os
import sys
import xml.etree.ElementTree as ET


def children(repo_dir):
    path = os.path.join(repo_dir, "compositeContent.xml")
    return [c.get("location") for c in ET.parse(path).findall("./children/child")]


def numbers(version):
    return tuple(int(n) for n in version.split("."))


def target_version(new_site):
    # org.testng.p2.feature_<major>.<minor>.<micro>.<qualifier>.jar
    features = os.listdir(os.path.join(new_site, "features"))
    if len(features) != 1:
        sys.exit(f"expected one feature in {new_site}, found {features}")
    return ".".join(features[0].split("_")[1].split(".")[:3])


def select(update_site, new_site):
    target = target_version(new_site)
    # an exact match is a rebuild; otherwise take the highest version below
    older = [v for v in children(update_site) if numbers(v) <= numbers(target)]
    if not older:
        sys.exit(f"no published site at or below {target}")
    version = max(older, key=numbers)
    sites = children(os.path.join(update_site, version))
    if len(sites) != 1:
        sys.exit(f"{version}/compositeContent.xml needs exactly one child, found {sites}")
    return "updatesites/" + sites[0].rstrip("/").rsplit("/", 1)[-1]


if __name__ == "__main__":
    print(select(*sys.argv[1:]))
