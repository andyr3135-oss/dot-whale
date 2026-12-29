# dot-whale 작업 규칙

- 원본 HackNyang-Dot-Cat(Apache-2.0)의 LICENSE, NOTICE와 파일 첫 줄의 고침 표시를 지우지 않는다. 고친 것은 NOTICE에 더한다.
- `config.json`, `window.json`, 실제 주소·사용자 이름·대화 제목을 커밋하지 않는다. 화면은 지어낸 이름으로 찍는다.
- 상태를 모르면 모른다고 보인다. 글이 들어갔는지 확인하지 못했으면 성공이라고 하지 않는다.
- 브라우저 확장은 대화 내용을 읽어 보내지 않고 127.0.0.1로만 보낸다.
- `install.ps1`은 Windows PowerShell 5.1에서 돌아야 하고, 다시 실행해도 설정을 지우지 않아야 한다.
- 고친 뒤 `python -m unittest discover tests`를 돌리고 GitHub의 windows 시험까지 확인해 VERIFICATION.md에 적는다.
