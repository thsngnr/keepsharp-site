#!/usr/bin/env bash
# Fails if app or store copy contains health or performance claims.
# KeepSharp is a fun mind exercise. It makes no medical or cognitive-benefit claims.
set -euo pipefail

cd "$(dirname "$0")/.."

PATHS=(.)

PATTERN='dementia|alzheimer|cognitive decline|prevent(s|ing)? memory loss|boost(s|ing)? (your )?iq|raise(s)? (your )?iq|scientifically (proven|backed|designed)|clinically|doctor[- ]recommended|neuroscien|brain health|improve(s)? (your )?memory|sharper brain|reverse aging|medical|therapy|therapeutic|\bcures?\b'

# The same claims in the app's other languages (dementia, Alzheimer's, brain health).
PATTERN="$PATTERN"'|demenz|démence|demencia|demência|demenza|dementie|demens|demence|demență|demensia|bunama|деменц|альцгеймер|альцгеймер|άνοια|αλτσχάιμερ|الخرف|الزهايمر|דמנציה|אלצהיימר|मनोभ्रंश|अल्ज़ाइमर|สมองเสื่อม|อัลไซเมอร์|sa sút trí tuệ|痴呆|失智|認知症|치매|알츠하이머|アルツハイマー|阿尔茨海默|阿茲海默|beyin sağlığı|gehirngesundheit|santé cérébrale|salud cerebral|saúde cerebral|salute del cervello'

if grep -rniE "$PATTERN" "${PATHS[@]}" \
    --include='*.swift' --include='*.strings' --include='*.xcstrings' \
    --include='*.txt' --include='*.md' --include='*.json' --include='*.plist' --include='*.html' --exclude-dir=.git; then
    echo
    echo "Copy check failed: the lines above read like health or performance claims."
    echo "Use 'fun mind exercise' language instead (see README, Copy guidelines)."
    exit 1
fi

echo "Copy check passed."
