<p align="center">
  <img src="docs/screenshots/demo.gif" alt="고래 네 마리가 일하는 중, 답 기다려요, 다 했어요로 바뀌는 dot-whale 창">
</p>

dot-whale
====================================

**Claude Code와 ChatGPT·Claude 웹이 일하는 중인지 도트 고래로 알려 주는 작은 Windows 창**

<a href="docs/presentation/dot-whale.pdf"><img src="https://raw.githubusercontent.com/andyr3135-oss/Portfolio-Data/main/docs/presentation/web/whale/01.webp" alt="dot-whale 소개 PPT 표지, 누르면 PDF 열기" width="480"></a>

**소개 PPT 7장** · **[바로 보기 (PDF)](docs/presentation/dot-whale.pdf)** · [PPT 내려받기](docs/presentation/dot-whale.pptx?raw=true) (편집하려면 [Pretendard](https://github.com/orioncactus/pretendard) 글꼴 필요) · [PPT 6개 모아 보기](https://github.com/andyr3135-oss/Portfolio-Data#ppt-모아-보기)

여러 컴퓨터에서 AI에게 일을 맡겨 두면 누가 끝났고 누가 답을 기다리는지 창마다 열어 봐야 합니다. dot-whale은 세션 하나를 고래 한 마리로 보여 줍니다. 답을 기다리면 부르고, 끝나면 물을 뿜고, 누르면 그 세션에 글을 넣거나 브라우저 탭을 엽니다.

![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0c3150)
![Python](https://img.shields.io/badge/Python-3.10+-3776ab)
![Tkinter](https://img.shields.io/badge/Tkinter-데스크톱%20창-0b6f86)
![asyncssh](https://img.shields.io/badge/asyncssh-SSH-334155)
![Extension](https://img.shields.io/badge/Chrome%20·%20Edge%20·%20Whale-확장%20프로그램-f59e0b)
[![windows](https://github.com/andyr3135-oss/dot-whale/actions/workflows/windows.yml/badge.svg)](https://github.com/andyr3135-oss/dot-whale/actions/workflows/windows.yml)

[한 줄 설치](#한-줄-설치) · [브라우저 고래](#브라우저-고래-한-번만) · [다른 컴퓨터의 Claude Code](#다른-컴퓨터의-claude-code) · [고래가 알리는 것](#고래가-알리는-것) · [창을 닫을 때](#창을-닫을-때) · [안전](#안전) · [검증 기록](VERIFICATION.md) · [개발 기록](DEVELOPMENT_LOG.md)

> [!NOTE]
> [HackNyang-Dot-Cat](https://github.com/hacknyang-back/HackNyang-Dot-Cat)(Apache-2.0)을 고친 프로그램입니다. 창과 SSH, 글 넣기의 바탕은 원본의 것입니다. 고래 그림, 브라우저 고래, 설치 프로그램과 그 밖에 고친 것은 [NOTICE](NOTICE)에 적었습니다.

한 줄 설치
--------

**PowerShell**을 열고 붙여 넣습니다. 관리자 권한은 필요 없습니다.

```powershell
irm https://raw.githubusercontent.com/andyr3135-oss/dot-whale/main/install.ps1 | iex
```

끝나면 고래 창이 바로 뜹니다. 다음부터는 바탕 화면의 **dot-whale**을 두 번 누릅니다.

| 하는 일 | 내용 |
| --- | --- |
| Python | 3.10 이상이 있으면 그대로 씀. 없으면 python.org의 3.12를 내 계정에만 설치 (서명 확인) |
| 프로그램 | `내 사용자 폴더\dot-whale`에 넣음 |
| 설정 | 처음이면 만들고, 이미 있으면 노드와 창 자리를 그대로 둠 |
| 업데이트 | 같은 한 줄을 다시 실행 |
| 지우기 | 창을 닫고 `dot-whale` 폴더와 바탕 화면 바로가기를 지움. 훅을 넣었다면 먼저 [뺌](#훅-안-해도-됨) |

ZIP으로 받았다면 압축을 풀고 `install.cmd`를 두 번 누릅니다.

브라우저 고래 (한 번만)
--------------------

ChatGPT와 Claude 탭도 고래로 보입니다. 브라우저가 확장 프로그램의 자동 설치를 막기 때문에 이 단계는 직접 해야 합니다.

1. 주소창에 `chrome://extensions`를 칩니다. Edge는 `edge://extensions`, 네이버 웨일은 `whale://extensions`입니다.
2. **개발자 모드**를 켜고 **압축해제된 확장 프로그램을 로드**를 누릅니다.
3. `내 사용자 폴더\dot-whale\extension`을 고릅니다.
4. 이미 열려 있던 ChatGPT와 Claude 탭을 새로 고칩니다.

dot-whale을 업데이트한 뒤에는 같은 화면에서 확장 프로그램의 새로 고침 단추를 누르고 탭도 새로 고칩니다.

고래가 알리는 것
--------------

<p align="center"><img src="docs/screenshots/states.png" alt="상태마다 다른 고래 일곱 가지와 여덟 가지 색" width="760"></p>

| 말 | 뜻 | Windows 알림 |
| :- | :- | :- |
| 답 기다려요! | 허락이나 질문 때문에 멈춤 | 뜸 |
| 다 했어요! | 답이 끝남 | 안 뜸. 고래로만 보임 |
| 멈췄어요 | 오류로 끝남 (보통 세션은 훅이 있어야 앎) | 뜸 |
| 연결 끊김, 모름 | 컴퓨터에 닿지 않거나 상태를 모름 | 안 뜸. 회색 고래로만 보임 |

"항상 위"를 꺼 두면 소식이 있을 때마다 창이 한 번 앞으로 나옵니다. 쓰던 창의 키보드는 뺏지 않습니다.

창을 닫을 때
----------

<p align="center"><img src="docs/screenshots/close.png" alt="X를 눌렀을 때 최소화할지 완전히 끌지 묻는 창과 오른쪽 위에 설정이 있는 고래 창" width="353"></p>

X를 처음 누르면 **최소화**할지 **완전히 끌지** 묻습니다. 고른 것을 기억하고, 창 위쪽의 **설정**에서 언제든 바꿉니다.

| 고른 것 | X를 누르면 |
| --- | --- |
| 물어보기 | 누를 때마다 물음 |
| 최소화 | 작업 표시줄로 내려가 계속 지켜봄. 소식이 있으면 키보드를 뺏지 않고 다시 올라옴 |
| 완전히 끄기 | 바로 끝남 |

최소화로 정했을 때 완전히 끄려면 **설정 → 지금 완전히 끄기**를 누르거나, 최소화된 창을 작업 표시줄에서 오른쪽 클릭해 닫습니다. 최소화한 채 바로가기를 또 눌러도 창이 두 개가 되지 않고 켜 둔 창이 올라옵니다.

어떻게 아는가
-----------

일을 맡긴 AI가 나를 부르고, 답을 받아 다시 일하기까지의 순서입니다. 누르면 크게 보입니다.

<p align="center"><a href="docs/screenshots/swimlane.webp"><img src="docs/screenshots/swimlane.webp" alt="스윔레인: 나, dot-whale, AI가 맡기기, 지켜보기, 부르기, 살펴보기, 답하기, 다시 일하기 순서로 이어진다. 연결이 끊기면 회색 고래로 보이고, 허락과 질문은 진짜 창에서 직접 답한다"></a></p>

내 PC의 Claude Code는 바로, 다른 컴퓨터의 Claude Code는 SSH로, ChatGPT와 Claude 탭은 확장 프로그램이 이 PC 안(127.0.0.1)으로 알려 줍니다. 브라우저 고래를 누르면 그 탭이 열립니다.

다른 컴퓨터의 Claude Code
----------------------

이 PC에서 그 컴퓨터로 SSH가 되어야 합니다. 새 PC에서는 열쇠도 새로 넣습니다.

1. 열쇠가 없으면 만듭니다: `ssh-keygen -t ed25519` (암호는 비움. 이미 있으면 덮어쓰지 않음)
2. 그 컴퓨터에서 지문을 봅니다: `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`
3. 공개 열쇠를 넣습니다. 지문이 같을 때만 `yes`라고 합니다.
   ```powershell
   type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh 사용자이름@주소 "umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys"
   ```
4. 창의 **[+ 노드]**에 이름과 주소를 넣습니다.
5. 그 컴퓨터에서 `tmux new -A -s work`를 치고 그 안에서 `claude`를 켭니다. tmux 밖이면 보이기만 하고 글은 넣지 못합니다.

설정 (`config.json`)
------------------

| 하고 싶은 것 | 적을 것 |
| --- | --- |
| 내 PC 고래 숨기기·보이기 | `"local": { "show": false }` 또는 `true`. 처음 설치할 때 `claude` 명령이 없으면 숨김 |
| X를 눌렀을 때 | 파일이 아니라 창의 **설정**에서 고름. [창을 닫을 때](#창을-닫을-때) |
| 브라우저 고래 끄기 | `"browser": false` |
| 노드 직접 적기 | `"vms": [{ "name": "이름", "ssh": "사용자이름@주소" }]` |

고친 뒤에는 창을 다시 켭니다. 예시는 [config.example.json](config.example.json)에 있습니다.

### 훅 (안 해도 됨)

뒤에서 명령이 돌아도 답이 끝난 때를 알고, 오류로 끝난 것도 가립니다. 노드의 `~/.claude/settings.json`을 백업하고 고칩니다. `dot-whale` 폴더에서 합니다.

```powershell
python hooks.py install "노드 이름"
python hooks.py remove "노드 이름"
```

안전
----

- 브라우저에서 받는 것은 상태, 대화 제목, 대화 주소입니다. 이 PC 안(127.0.0.1)에서만 받고 대화 내용은 받지 않습니다.
- SSH는 열쇠로만 접속합니다. 비밀번호를 묻거나 저장하지 않고, 지문을 확인하지 않은 컴퓨터에는 접속하지 않습니다.
- 노드 주소가 든 `config.json`은 Git에 올리지 않습니다.
- 자동 시작과 레지스트리는 건드리지 않습니다. Python을 새로 설치할 때 Python 설치 프로그램이 남기는 것은 예외입니다.

한계
----

- Windows 전용입니다.
- ChatGPT나 Claude 웹의 화면 구조가 바뀌면 브라우저 고래가 상태를 잘못 읽을 수 있습니다.
- 브라우저 고래에는 글을 넣지 못합니다.

확인한 범위는 [VERIFICATION.md](VERIFICATION.md)에 있습니다. 시험은 `python -m unittest discover tests`, 가짜 노드로 구경하기는 `python tests/demo.py`입니다.

라이선스
-------

[Apache License 2.0](LICENSE). 원본은 [HackNyang-Dot-Cat](https://github.com/hacknyang-back/HackNyang-Dot-Cat)이고 고친 것은 [NOTICE](NOTICE)에 있습니다.
