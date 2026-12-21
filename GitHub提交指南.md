# 「今日一格」GitHub 提交 · 傻瓜式操作指南

> 面向完全没用过 Git 的同学。全程复制粘贴命令即可。
> 环境：Windows，你已经装好了 Git（如果没有，第 0 步会告诉你怎么装）。

---

## 第 0 步：确认 Git 已安装

打开「开始菜单 → 搜索 cmd → 回车」，在弹出的黑窗口里输入：

```
git --version
```

如果显示类似 `git version 2.xx.x` 就说明装好了，可以直接去第 1 步。
如果提示"不是内部或外部命令"，去 https://git-scm.com/download/win 下载安装，
一路点「Next」即可（不用改任何选项），装完重新打开 cmd 再试一次。

---

## 第 1 步：在网页上创建一个空仓库

1. 打开 https://github.com ，登录你的账号。
2. 点右上角「+」→「New repository」。
3. 填写（其他都不用改）：
   - Repository name：`jinyige`（或你喜欢的英文名字，不要用中文）
   - Description（可填）：`今日一格 · 面向大学生的兴趣探索决策工具`
   - 勾选 ☑ **Add a README file**（这样仓库不是完全空的，新手更稳）
4. 点绿色按钮「Create repository」。
5. 创建后页面会显示一个绿色的「<> Code」按钮，点它，
   在「Local」标签下选「HTTPS」，会看到一行地址，类似：

   ```
   https://github.com/你的用户名/jinyige.git
   ```

   复制这个地址，等下要用。

---

## 第 2 步：把项目文件夹变成 Git 仓库

在 cmd 里**逐行**输入（每行输完按回车），把 `你的用户名` 换成你自己的：

```
cd /d C:\Users\oudyt\WorkBuddy\2026-11-29-18-19-35\homework\今日一格
git init
git remote add origin https://github.com/你的用户名/jinyige.git
```

> 如果 `git remote add` 提示已存在，用这条覆盖：
> `git remote set-url origin https://github.com/你的用户名/jinyige.git`

---

## 第 3 步：配置身份（只需做一次）

```
git config user.name "你的GitHub用户名"
git config user.email "你注册GitHub用的邮箱"
```

---

## 第 4 步：把所有文件加进去并提交

**逐行**输入：

```
git add .
git commit -m "今日一格：685张探索卡 + 6新分类重做 + 百宝箱五格 + 玻璃UI + AI总结"
```

看到一大堆 `create mode 100644 ...` 就说明提交成功了。

---

## 第 5 步：推送到 GitHub

```
git branch -M main
git push -u origin main
```

这时浏览器可能会弹出 GitHub 登录窗口，或者让你输入用户名/密码。
**注意：密码处要填 Personal Access Token（个人访问令牌），不是你的登录密码。**
获取方法见下一节。推送成功后，刷新你的仓库页面，就能看到所有文件了。

---

## 第 5.5 步：如果推送要求 Token（大概率会遇到）

1. 打开 https://github.com/settings/tokens
2. 点「Generate new token」→「Generate new token (classic)」
3. 设置：
   - Note：`作业提交`
   - Expiration：选 90 days
   - 勾选 ☑ **repo**（这一项就够了）
4. 拉到最底下点「Generate token」，**立刻复制那串以 `ghp_` 开头的字符**
   （页面关闭后就再也看不到了）。
5. 回到 cmd 重新执行 `git push -u origin main`：
   - Username：填你的 GitHub 用户名
   - Password：**粘贴刚才那串 token**（粘贴时屏幕不显示任何字符，是正常的，直接回车）

---

## 第 6 步：以后改了文件怎么再提交？

每次改完代码，重复这三条即可：

```
git add .
git commit -m "说明这次改了什么"
git push
```

---

## 第 7 步（可选，加分项）：开启网页在线预览

想让别人打开链接就能玩，不用下载文件：

1. 打开你的仓库页面 → 上方菜单「Settings」
2. 左侧找到「Pages」（在 Code and automation 分组下）
3. Source 选择 `Deploy from a branch`
4. Branch 选 `main`，文件夹选 `/ (root)`，点 Save
5. 等 1~2 分钟刷新，页面顶部会出现一个网址，类似：
   `https://你的用户名.github.io/jinyige/`
6. 把这个链接写进报告第五章"运行方式"，面试官点开就能看到成品。

> 注意：Pages 打开的是 `index.html`（源码版），同目录下的 `data.js`/`style.css`/`app.js` 都会一起上传，
> 所以在线版功能完整。单文件版也可以照常双击本地运行。

---

## 常见问题速查

| 现象 | 原因 | 解决 |
|---|---|---|
| `git: not a command` | 没装 Git | 见第 0 步 |
| `fatal: remote origin already exists` | 地址加过一次 | 用 `git remote set-url origin ...` |
| push 时 `Authentication failed` | 用了登录密码 | 改用 Token（第 5.5 步） |
| 网页打开是空白 | 漏传了 data.js | 确认 4 个文件都在仓库根目录 |
| 中文文件名乱码 | 编码问题 | 不影响运行，可不处理 |
| 想删掉重来 | 误提交了敏感信息 | 再开一个新仓库最省事 |

---

## 提交前 checklist

- [ ] 仓库里有：`index.html`、`style.css`、`app.js`、`data.js`
- [ ] 有 `data/explorations.json`（685 条数据）、`mini_data.js` 和 `README.md`
- [ ] `今日一格-单文件版.html` 也在（双击演示用）
- [ ] 报告里写了 GitHub 仓库地址
- [ ] （可选）Pages 在线预览链接可用
