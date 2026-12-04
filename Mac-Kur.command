#!/bin/bash
# Çift tıklayın. "Açılamıyor" uyarısı çıkarsa: sağ tık → Aç.
cd "$(dirname "$0")"
bash ./kurulum/mac.sh
echo
read -r -p "Kapatmak için Enter'a basın..."
