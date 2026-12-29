from curl_cffi import requests as re

def pl_request(location,dish_name):
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/jxl,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'priority': 'u=0, i',
        'referer': 'https://www.zomato.com/surat/delivery',
        'sec-ch-ua': '"Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36',
        # 'cookie': 'fre=0; rd=1380000; zl=en; fbtrack=dc7c0a372c4777c352c3b648b1a56e1e; _fbp=fb.1.1798022417882.411193121638737042; uspl=true; cid=2c4e3ed9-0308-4d16-a237-3a5c99f7e944; G_ENABLED_IDPS=google; v_uuid=7b3047e0-75e6-49da-83cb-ac17e036fdcb; hy-en=1; zat=xSk1eEpGmGtAAB7ib3vOMdPYi81hau2wc6D0wXu-XeM.94JwVj3fANiAhEhjv-evR14ogOWbL3hTPJMCAOuqmEg; ttaz=1800645296; _gcl_au=1.1.362696853.1798022417.190102205.1798052487.1798053334; _ga_2NKE6R5GNY=GS2.2.s1798111389$o10$g0$t1798111389$j60$l0$h0; PHPSESSID=79f0456fd772ae4376d08e3c6bf5bffa; csrf=0025fd6eb1baf3d7803b24b2fdbd3fa2; fbcity=38; ltv=38; lty=38; locus=%7B%22addressId%22%3A0%2C%22lat%22%3A21.17%2C%22lng%22%3A72.83%2C%22cityId%22%3A38%2C%22ltv%22%3A38%2C%22lty%22%3A%22city%22%2C%22fetchFromGoogle%22%3Afalse%2C%22dszId%22%3A12193%2C%22fen%22%3A%22Surat%22%7D; ak_bmsc=99E76E1CB680D09CA640D57DF86A8883~000000000000000000000000000000~YAAQtvQ3F5kccHyiAQAAJQRCwAKqTF1FPMaD+/nQCeZBYNFBlPIPcMjo+WBSeq/Wwt/FonZwb/kntuvWykOzzqMp8DWMGkdRCXZJVl5cRW3B+Y7EfkHdCDycozgSs6cFDe/XxdgYXV3DkE2SFfzSI0PUPyEYQZXkUqnPcUKtPgZ2EKb/jxmfLz1RUx3IERTrPY9h19n4ofiFxiCW1IwxX7nmYZry+kI+rXtr5N2Mlm8dRPo+HN6d/DaIlULat/+xZ5uOkpXxvnjsLejat9GeXe/XDDzOgmZdRNI0UHACebHFqlRHv9e1XMCBWM3T7TolTOOPgSLp0rd6dwuaBDcM2xp82SAljek5cV8QhKlpaL/Nj4HAUjiENHr93J7mTvo9Hb2G0uhCMSg+OHU=; _gid=GA1.2.1595006093.1798521882; _abck=441745F203DACCA34D4FFA6C0378D1AB~-1~YAAQ3p7aF/8lZIKiAQAA1glCwBHNGKJzGt8YaWCjz9kbGr+uF4WHRrWTK7kLMccG1TfViccSwRm5L8hT+Kqk3tc5FQDBWJ8R2rtfBve6G70LwA0Iu4rbHE88LsL52fUPzuZHUCdkFWe0jdC12ryyPsrvN1/7f7AiYjtWuW/aVbzlA2QuabXVrTPAzANYFjCRYOhA0oof0xasBGoWvZeLJl3PZbvQcSH/MbBeQPldoezfCN/zsrVIEvcHNEqt00t9WCYXqcBWALWoVR6Knc1vTl/45i8RNDSr0qEBFBsVJoottRHVAMaHWu7fw2c4xZQ88HjtCnTGqHvDyJcIhpvUaEPzliYgiqQFLoOzB9P9dcdvpkFaxRSUG5GhILRmDiLo64Jbc62p4dXL7sxU/ANrRkXxrsuu4FUxlgCxZANly8jJyvkmeZwH9INdVsbGliV/TLIma5BEIVL2xlpWGbxaAEU2oGc=~-1~-1~-1~-1~-1; bm_sz=F0B9A4E97B2E172BD78AA8FCC441D2DA~YAAQ3p7aFwEmZIKiAQAA1glCwAIFLUAShfiH6QfFdY/0BcX+2vRRwYFUwr3zD/8V9V/eXi0ob06JIbepHS4xSHFUpmiNUfdnh7OQCqEAQGU+ImDtOyn/npC+uYYb6PTPeJLH0BJNUUcxqkdKznNKCYyFqltpSPpdQEPV6tneZ7vApMqTNWR4Pg9FxbkM9l8EHQ2PJNP9G0WYY5RVxdI3NlfQicdKYKyanmvXpdjjj42BfNyAjJ4hVzp6H+dTrPlPsVUnMTFLzYiIieZGkwAcOHpjty0LbDSh2ET/cUHsP6lmYl0CySwhLv0tIXX2dG7EYubPuaimIOIP+4idtzOdw8eF3H8NLs8gDMsp8RLgzzG9wfy2SmXg~3160376~3485746; bm_sv=6B16904103D37975E56A542D04AC025B~YAAQ3p7aFwMmZIKiAQAAkwpCwAKmUXPQMJrC7RfxqlrDUifmKoOH38M3j95UOAuusxU9HPalnVn8sp6D9MVEFlrPxIwtncYughWBTZu9JDzOUJPV6ykpMUFxNR1Mg9WjI5+/fp+FKUUVyRKkZUJ5+LTKRGGrBteVJSUDQwExhaq09C+Ps7kD/8KHF4iUIWrSjZh9Fi5ykNUZ3uaw2OFtD3M4YRPDQ8n9ejGSWPvxYOaZwtA9lcO6Uom+fHbwq0yD~1; _gat_global=1; _gat_country=1; _ga_2XVFHLPTVP=GS2.1.s1798521883$o12$g1$t1798522373$j60$l0$h0; _ga=GA1.1.1497969223.1798022416; g_state={"i_l":0,"i_ll":1798522373343,"i_b":"U43doam97MsW8j/nqA/BIbjBuYUtbU/TPGRivVB9HcM","i_e":{"enable_itp_optimization":24},"i_et":1798522373343}; _ga_X6B66E85ZJ=GS2.2.s1798521883$o11$g1$t1798522373$j60$l0$h0; _dd_s=rum=0&expire=1798523294524; AWSALBTG=wCeUyzdF28UY0NKkcoBvcNk0pZLJ175hwPP3JMtPPzyVZnYnTbXvtG8LNDIvnsPdxruV2GwDU3tQRypjtc1hKh9bjDXaygLsX62YVyPm0k+3TrLePg99bkFv23rhsVveBOB7yZYIKRdpVl3lakAkISxeUHF/tUVyD0Imsfdv4WKq; AWSALBTGCORS=wCeUyzdF28UY0NKkcoBvcNk0pZLJ175hwPP3JMtPPzyVZnYnTbXvtG8LNDIvnsPdxruV2GwDU3tQRypjtc1hKh9bjDXaygLsX62YVyPm0k+3TrLePg99bkFv23rhsVveBOB7yZYIKRdpVl3lakAkISxeUHF/tUVyD0Imsfdv4WKq',
    }

    response = re.get(f'https://www.zomato.com/{location}/delivery/dish-{dish_name}', headers=headers,impersonate='chrome146')
    print(response.status_code)
    return response.text
def request(url):
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'cache-control': 'max-age=0',
        'priority': 'u=0, i',
        'sec-ch-ua': '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        # 'cookie': 'PHPSESSID=6fe128531e0f4aad773e880cb969289e; csrf=0da55ef6665e4887c1bb89ff056c0e3c; fre=0; rd=1380000; zl=en; fbtrack=1ccb6e57c5c30dd0db83535a895cd21a; ak_bmsc=152C15788FAFE57FEB9F3320F69D4904~000000000000000000000000000000~YAAQMxzFF2cB6yieAQAAt07KYh8jWpxfZE3kmqHHTBXoKLmVF+iViTbzmkkagCx/LAq6HobobFw1fti7QrpDZfzxWzfgK5DKPQ2F8GMczdYaojfaqX7t+HE/Lkd2zcs4JRJaRm+Cd/ut+4hT32caWw+h86/uPzsnPKhGbqHYvwjhbq1x52uu4VeDVrwvWow6c5/xfzj2Up2cGvSvDcLhuO8Q1UQ4jZS3gYxh7y9EWU5JGn97i9ykf5aw72cu00eFerp+vwc9lUK0HIj5vNfsTN4Ipg4FRqHkYr+mWenyJ91Pxadqk9sWZd/sgyZ94lOEDmMFz25aeRcOmUMpYv1+aDtBvHBgBCvQ8EbBKOZMAP+6Tdrn2BSXisQ7MBFYIkXDZC23Gya5qxIUJVtt; _gid=GA1.2.1193710019.1779773887; expab=1; session_id=3779773ba6792-83bd-481f-b96d-6b3ca268c8e5; _fbp=fb.1.1779773886915.587586527196011226; _gcl_au=1.1.173418253.1779773887; dpr=2; _ga_2NKE6R5GNY=GS2.2.s1779773887$o1$g1$t1779774671$j13$l0$h0; fbcity=12045; ltv=12045; lty=12045; locus=%7B%22addressId%22%3A0%2C%22lat%22%3A22.73509%2C%22lng%22%3A72.44008%2C%22cityId%22%3A12045%2C%22ltv%22%3A12045%2C%22lty%22%3A%22city%22%2C%22fetchFromGoogle%22%3Afalse%2C%22dszId%22%3A65864%2C%22fen%22%3A%22Dholka%22%7D; _ga_2XVFHLPTVP=GS2.1.s1779773887$o1$g1$t1779774753$j23$l0$h0; _ga=GA1.1.1089543373.1779773887; _ga_X6B66E85ZJ=GS2.2.s1779773887$o1$g1$t1779774753$j25$l0$h0; g_state={"i_l":0,"i_ll":1779774753392,"i_b":"2OpNBMKSEUAE4v5Hwr8/FfVy/JfsfBM8DNXLYbMO7eQ","i_e":{"enable_itp_optimization":0},"i_et":1779773908718}; AWSALBTG=AIeZI5JXkOXmUoQLMwz6c+tLxYtKIaNbj1WLSXdpxv3hrrJrM5LEtClbnTvAxsfi3l6emBkZmHxiE9qUK/O7n56j9+T+fnHKHHV3KJnjn0oIuTS8gSn5jYSWPH6mIW48yNHFA5njl1FFDtHBRK9lu7UBJNGwmwTyiVxThXFFqvB4; AWSALBTGCORS=AIeZI5JXkOXmUoQLMwz6c+tLxYtKIaNbj1WLSXdpxv3hrrJrM5LEtClbnTvAxsfi3l6emBkZmHxiE9qUK/O7n56j9+T+fnHKHHV3KJnjn0oIuTS8gSn5jYSWPH6mIW48yNHFA5njl1FFDtHBRK9lu7UBJNGwmwTyiVxThXFFqvB4; _dd_s=aid=2ee63348-bee2-458b-b527-1583338eb845&rum=0&expire=1779776280186',
    }

    response = re.get(url, headers=headers,impersonate="chrome120")
    print(response.status_code)
    try:
        if response.status_code == 200:
            return response.text
    except Exception as e:
        print(f"Error: {e}")
        return None