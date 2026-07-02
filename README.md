# block-somearea-users

## 中文版

我做了这些：

- 创建 Skill：`block-somearea-users`
- 写入三套顺位方案：Cloudflare/WAF -> Nginx/Apache -> 应用代码
- 定义“不生效就自动执行下一套”的判断标准
- 加入 Cloudflare、服务器层、应用层、测试报告四份参考文档
- 加入辅助脚本：`scripts/area_block_helper.py`
- 本地校验通过：`Skill is valid!`
- 敏感信息扫描无命中
- GitHub 仓库确认是 `PUBLIC`

以后你可以这样调用：

```text
使用 $block-somearea-users 帮我屏蔽某个地区的用户。

域名：
example.com

需要覆盖：
example.com
www.example.com
uploads.example.com

要求：
优先使用 Cloudflare WAF；如果不生效，自动顺位执行服务器层或应用代码层；最后实际测试并输出报告。
```

另外我为了跑 Skill 校验器安装了 `PyYAML 6.0.3` 到用户 Python 环境。

---

## English Version

Here is what I did:

- Created the Skill: `block-somearea-users`
- Added three fallback layers in order: Cloudflare/WAF -> Nginx/Apache -> application code
- Defined the criteria for “if one layer does not work, automatically proceed to the next one”
- Added four reference documents: Cloudflare, server layer, application layer, and testing/reporting
- Added the helper script: `scripts/area_block_helper.py`
- Passed local validation: `Skill is valid!`
- Confirmed that the sensitive-information scan found no matches
- Confirmed that the GitHub repository is `PUBLIC`

You can call it like this in the future:

```text
Use $block-somearea-users to help me block users from a specific region.

Domain:
example.com

Hostnames to cover:
example.com
www.example.com
uploads.example.com

Requirements:
Prefer Cloudflare WAF first. If it does not work, automatically fall back to the server layer or application-code layer. Finally, run real tests and produce a report.
```

I also installed `PyYAML 6.0.3` into the user Python environment so the Skill validator could run.
