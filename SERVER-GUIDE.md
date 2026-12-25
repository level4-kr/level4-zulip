# 기관 전용 채팅 앱을 쓰도록 Zulip 서버 고치기

이 문서는 Level4 채팅 앱(기관마다 따로 만드는 Zulip 앱)을 쓰려는 기관의
Zulip 서버 관리자를 위한 안내입니다.
예시 값은 생명의료정보학교실(`chat.bmi.pusan.ac.kr`)이고,
다른 기관은 서버 주소와 앱 ID만 바꾸면 됩니다.

| 항목 | 생명의료정보학교실 값 |
| --- | --- |
| 서버 주소 | `https://chat.bmi.pusan.ac.kr` |
| 앱 ID (앱의 URL 스킴) | `kr.ac.pusan.bmi.chat` |
| Zulip 버전 | 13.5 (feature level 517) |
| 로그인 방식 | DARI OpenID Connect (`oidc:dari`)만 사용, 비밀번호 로그인 없음 |

## 1. 왜 서버를 고쳐야 하나

모바일 앱에서 SSO(이 서버는 DARI)로 로그인하면 이렇게 진행됩니다.

1. 앱이 브라우저로 `https://<서버><login_url>?mobile_flow_otp=<일회용 값>`을 엽니다.
2. 사용자가 DARI에서 로그인합니다.
3. Zulip 서버가 로그인 결과(암호화된 API 키)를 `zulip://login?...` 주소로 돌려보냅니다.

3번의 `zulip://`는 공식 Zulip 앱만 받는 주소라서,
기관 전용 앱으로는 로그인 결과가 돌아오지 않습니다.
이 서버는 비밀번호 로그인이 없으므로, 서버를 고치지 않으면 전용 앱에서 로그인할 방법이 없습니다.

Level4 패치는 이 주소 하나만 바꿉니다.
설정 `REALM_MOBILE_URL_SCHEMES`에 등록한 조직은 `<앱 ID>://login?...`으로 돌려보내고,
등록하지 않은 조직은 지금처럼 `zulip://`을 사용합니다.
바뀌는 곳은 `zerver/views/auth.py`의 `create_response_for_otp_flow` 한 군데입니다
(커밋 [9ef5527](https://github.com/level4-kr/level4-zulip/commit/9ef5527a89ddc8094c07a6f4c0e0295ef55a5391)).

DARI 쪽은 바꿀 것이 없습니다.
DARI는 지금처럼 Zulip 서버(`/complete/oidc/`)로 돌아오고, 앱으로 넘기는 일은 그다음에 Zulip이 합니다.

## 2. 먼저 알아 둘 영향

- 설정을 켜면 **이 조직에서는 공식 Zulip 모바일 앱의 SSO 로그인이 더 이상 공식 앱으로 돌아오지 않습니다.**
  이 서버는 비밀번호 로그인이 없으므로, 공식 앱으로는 새로 로그인할 수 없게 됩니다.
  이미 로그인해 있는 공식 앱은 계속 동작합니다.
  전용 앱을 배포한 다음 설정을 켜는 것이 좋습니다.
- 웹 브라우저와 데스크톱 앱 로그인은 영향이 없습니다.
- 되돌리려면 설정을 지우고 서버를 다시 시작하면 됩니다(6절).

## 3. 패치된 Zulip으로 바꾸기

서버 설치 방식에 맞는 방법 하나를 고릅니다.
시작하기 전에 평소 하던 백업을 하세요.
업그레이드 도중에는 서버가 잠시 멈춥니다.

패치 저장소는 공개입니다:
`https://github.com/level4-kr/level4-zulip.git`, 브랜치 `level4-13.x` (Zulip 13.5 + 패치).

### 방법 A. 일반 설치(설치 스크립트로 설치한 서버), 권장

1. `/etc/zulip/zulip.conf`에 저장소를 지정합니다.

   ```ini
   [deployment]
   git_repo_url = https://github.com/level4-kr/level4-zulip.git
   ```

2. 브랜치로 업그레이드합니다(root로 실행).

   ```bash
   /home/zulip/deployments/current/scripts/upgrade-zulip-from-git level4-13.x
   ```

   Git에서 업그레이드하면 프런트엔드를 새로 빌드하므로 정식 릴리스 업그레이드보다 오래 걸리고
   메모리도 더 사용합니다(Zulip 문서의 "Upgrading from a Git repository" 참고).

### 방법 B. docker-zulip

Zulip 이미지를 패치 저장소에서 빌드합니다.

```bash
docker compose build \
  --build-arg ZULIP_GIT_URL=https://github.com/level4-kr/level4-zulip.git \
  --build-arg ZULIP_GIT_REF=level4-13.x \
  zulip
docker compose up -d
```

### 방법 C. 급할 때: 패치만 직접 적용

지금 설치본에 패치만 얹습니다.
다음 Zulip 업그레이드 때 사라지므로 임시로만 쓰세요(그때는 방법 A로 옮깁니다).

```bash
cd /home/zulip/deployments/current
curl -fsSL https://github.com/level4-kr/level4-zulip/commit/9ef5527a89ddc8094c07a6f4c0e0295ef55a5391.patch -o /tmp/level4.patch
patch -p1 --dry-run < /tmp/level4.patch   # 실패 없이 끝나는지 먼저 확인
patch -p1 < /tmp/level4.patch
su zulip -c /home/zulip/deployments/current/scripts/restart-server
```

패치에는 안내 문서(`LEVEL4.md`)도 들어 있어서 그 파일도 함께 생깁니다.

## 4. 설정 켜기

일반 설치는 `/etc/zulip/settings.py`에 추가합니다.

```python
REALM_MOBILE_URL_SCHEMES = {
    "https://chat.bmi.pusan.ac.kr": "kr.ac.pusan.bmi.chat",
}
```

```bash
su zulip -c /home/zulip/deployments/current/scripts/restart-server
```

docker-zulip은 compose의 환경 변수로 넣습니다.
`{`로 시작하는 값은 Python 값으로 그대로 들어갑니다.

```yaml
SETTING_REALM_MOBILE_URL_SCHEMES: '{"https://chat.bmi.pusan.ac.kr": "kr.ac.pusan.bmi.chat"}'
```

키는 조직 주소(끝에 `/` 없이), 값은 앱 ID입니다.
한 서버에 조직이 여럿이면 조직마다 한 줄씩 넣습니다.

## 5. Level4 비서 연동을 위한 확인

전용 앱의 "더보기 > Level4 계정 연동"은 로그인한 사용자 이름으로 이 서버에 비서 봇을 만듭니다.
그래서 사용자가 봇을 만들 수 있어야 합니다.

- 조직 설정 > 조직 권한 > **"Who can create any bot"**(모든 봇을 만들 수 있는 사람)이
  `Members`(기본값)이거나 그보다 넓어야 합니다.
- Level4 비서 서버가 이 Zulip 서버의 API(`https://chat.bmi.pusan.ac.kr/api/v1/`)에
  인터넷으로 접속할 수 있어야 합니다.
  학교 방화벽이 외부 접속을 막고 있다면 Level4에 알려 주세요.

## 6. 확인과 되돌리기

### 확인

1. 로그인 주소를 찾습니다.

   ```bash
   curl -s https://chat.bmi.pusan.ac.kr/api/v1/server_settings | python3 -m json.tool | grep login_url
   ```

   생명의료정보학교실은 `/accounts/login/social/oidc/dari`입니다.

2. 일회용 값을 만듭니다: `openssl rand -hex 32`

3. PC 브라우저에서 다음 주소를 열고 DARI 로그인을 끝냅니다.

   ```
   https://chat.bmi.pusan.ac.kr/accounts/login/social/oidc/dari?mobile_flow_otp=<2번 값>
   ```

4. 마지막에 브라우저가 `kr.ac.pusan.bmi.chat://login?...`을 열려고 하면 성공입니다
   (PC에는 그 앱이 없으므로 "열 수 없음"이 정상입니다).
   `zulip://login?...`이 나오면 패치나 설정이 적용되지 않은 것입니다.
   설정 키가 조직 주소와 정확히 같은지(https, 끝에 `/` 없음) 확인하세요.

5. 휴대폰에서 전용 앱을 설치하고 DARI로 로그인해 봅니다.

### 되돌리기

`REALM_MOBILE_URL_SCHEMES` 줄(docker-zulip은 환경 변수)을 지우고 서버를 다시 시작하면
곧바로 `zulip://`로 돌아갑니다.
패치된 코드는 설정이 없으면 원래 Zulip과 똑같이 동작하므로 코드까지 되돌릴 필요는 없습니다.

## 7. 앞으로의 업그레이드

- `level4-13.x`는 Zulip 13.5에 이 패치 하나만 얹은 브랜치입니다.
  Zulip 새 버전이 나오면 Level4가 그 버전에 패치를 다시 얹은 브랜치를 만듭니다.
  업그레이드 전에 Level4에 확인하세요.
- 방법 A로 바꾼 서버에서 그냥 `upgrade-zulip` 등으로 공식 릴리스로 올리면 패치가 빠집니다.
  그러면 전용 앱 로그인이 다시 `zulip://`로 가서 동작하지 않습니다.
