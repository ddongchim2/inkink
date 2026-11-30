# 잉크룸
index.html을 직접 열면 개인 연습 모드로 사용할 수 있습니다. 온라인 합작은 서버가 필요합니다.
Python 3.10 이상 설치 후 이 폴더에서 `python -m pip install -r requirements.txt`, `python server.py` 실행. 브라우저에서 http://localhost:8080 접속. 같은 네트워크에서는 서버 PC의 내부 IP로 접속 가능. 인터넷 친구와 사용하려면 WebSocket을 지원하는 호스팅에 배포하고 HTTPS 공개 주소를 공유하세요. PORT 환경변수 지원. DRAW_DB로 SQLite 저장 경로 지정. 영속 디스크를 사용해야 재배포 후에도 그림이 남습니다.
방 주소의 해시가 방 ID입니다. 링크를 아는 누구나 접속 및 편집할 수 있습니다. 인증, 권한, 악성 입력 방어, 대규모 트래픽 대응은 아직 없는 프로토타입입니다. 공개 배포 전 보완하세요.
필압은 브라우저 Pointer Events를 사용합니다. Windows Ink 등 드라이버 설정에 따라 실제 필압 지원 여부가 달라집니다.
