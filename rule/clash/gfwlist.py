import os
import requests
import base64
import re

def download_file(url, output_file):
    """Download the list.txt file from the URL."""
    response = requests.get(url)
    if response.status_code == 200:
        with open(output_file, 'wb') as f:
            f.write(response.content)
        print(f"Downloaded file from {url} and saved to {output_file}")
    else:
        print(f"Failed to download file from {url}. Status code: {response.status_code}")

def base64_encode_file(input_file):
    """Base64 encode the content of the file."""
    with open(input_file, 'rb') as f:
        file_content = f.read()
    encoded_content = base64.b64encode(file_content).decode('utf-8')
    return encoded_content

def base64_decode_file(input_file):
    """Base64 decode the content of the file."""
    with open(input_file, 'r', encoding='utf-8') as f:
        file_content = f.read()
    decoded_content = base64.b64decode(file_content)
    return decoded_content

def modify_gfwlist(input_file, output_file, new_rules):
    """Modify the list.txt file with new rules."""
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Append new rules to the file
    with open(output_file, 'a', encoding='utf-8') as f:
        for rule in new_rules:
            f.write(f"\n{rule}")

    print(f"New rules have been added to {output_file}")

def parse_gfwlist_to_clash(input_file, output_file, whitelist_file):
    """Parse and convert gfwlist to Clash rules."""
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    clash_rules = []
    whitelist_rules = []
    in_whitelist = False

    for line in lines:
        line = line.strip()

        if line.startswith("!") or not line:
            continue

        if "Whitelist Start" in line:
            in_whitelist = True
            continue

        if "Whitelist End" in line:
            in_whitelist = False
            continue

        if line.startswith("||"):
            domain = line[2:].strip()
            if in_whitelist:
                whitelist_rules.append(f"DOMAIN-SUFFIX,{domain},DIRECT")
            else:
                clash_rules.append(f"DOMAIN-SUFFIX,{domain},Proxy")

        elif line.startswith("http://") or line.startswith("https://"):
            url = line.strip()
            if in_whitelist:
                whitelist_rules.append(f"DOMAIN,{url},DIRECT")
            else:
                clash_rules.append(f"DOMAIN,{url},Proxy")

        elif line.startswith("."):
            domain_suffix = line.strip()
            if in_whitelist:
                whitelist_rules.append(f"DOMAIN-SUFFIX,{domain_suffix[1:]},DIRECT")
            else:
                clash_rules.append(f"DOMAIN-SUFFIX,{domain_suffix[1:]},Proxy")

        elif line.startswith("@@||"):
            domain = line[4:].strip()
            whitelist_rules.append(f"DOMAIN-SUFFIX,{domain},DIRECT")

        # 处理单个 IP 地址
        elif re.match(r"^\d+\.\d+\.\d+\.\d+$", line):
            clash_rules.append(f"IP-CIDR,{line}/32,Proxy")

        # 处理带端口的 IP 地址
        elif re.match(r"^\d+\.\d+\.\d+\.\d+:\d+$", line):
            ip = line.split(":")[0]
            clash_rules.append(f"IP-CIDR,{ip}/32,Proxy")

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Clash rules generated from GFWList\n")
        f.write("# Proxy rules\n\n")
        for rule in clash_rules:
            f.write(rule + '\n')

    with open(whitelist_file, 'w', encoding='utf-8') as f:
        f.write("# Whitelist rules\n\n")
        for rule in whitelist_rules:
            f.write(rule + '\n')

    print(f"Clash rules saved to {output_file}")
    print(f"Whitelist rules saved to {whitelist_file}")

def main():
    url = "https://raw.githubusercontent.com/gfwlist/gfwlist/master/gfwlist.txt"  # Replace with actual URL
    # https://github.com/gfwlist/gfwlist?tab=readme-ov-file#
    downloaded_file = "gfwlist_gfwlist.txt"
    decoded_file = "gfwlist_list.txt"
    clash_file = "gfwlist_proxy.list"
    whitelist_file = "gfwlist_DIRECT.list"

    # Download the file
    download_file(url, downloaded_file)

    # If the file is Base64 encoded, decode it first
    decoded_content = base64_decode_file(downloaded_file)
    with open(decoded_file, 'wb') as f:
        f.write(decoded_content)
    print(f"Base64 decoded content saved to {decoded_file}")

    # Convert the downloaded file to Clash rules
    parse_gfwlist_to_clash(decoded_file, clash_file, whitelist_file)

if __name__ == "__main__":
    main()

