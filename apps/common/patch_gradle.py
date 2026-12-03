"""cap add android 로 만든 안드로이드 프로젝트에 서명·버전을 넣어요."""
import re, sys
p = sys.argv[1] + "/android/app/build.gradle"
s = open(p).read()
s = re.sub(r'versionCode \d+', 'versionCode((System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInteger())', s)
s = re.sub(r'versionName "[^"]*"', 'versionName "1.0." + (System.getenv("GITHUB_RUN_NUMBER") ?: "0")', s)
s = s.replace("    buildTypes {", '''    signingConfigs {
        thai {
            storeFile file("thaifast.jks")
            storePassword "thaifast2026"
            keyAlias "thaifast"
            keyPassword "thaifast2026"
        }
    }
    buildTypes {''', 1)
s = s.replace("        release {", "        release {\n            signingConfig signingConfigs.thai", 1)
open(p, "w").write(s)
print("patched", p)
