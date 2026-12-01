# KinShield Vietnamese Anti-Scam 100-Case Benchmark Report

- **Timestamp (UTC):** `2026-12-01T13:12:01.764877+00:00`
- **Target Service:** `https://api-ai.kinshield.click` (`provider=claude`, `text_model=claude-haiku-5-5`, `vision_model=claude-sonnet-5-5`, `rag_patterns=22`)
- **Dataset Composition:** **100** diverse real-world Vietnamese cases (`65` scam + `35` benign/hard-negative) across **6 suites**
- **Wall-Clock Execution Time:** `204.27s` (`concurrency=4`)

## 1. Overall & Per-Suite Performance

| Suite | Passed | Accuracy | Precision | Recall | F1-Score | FPR | Avg Latency | P95 Latency |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **OVERALL (All 6 Suites)** | **95/100** | **95.0%** | **96.88%** | **95.38%** | **96.12%** | **5.71%** | **8020.5 ms** | **11378.5 ms** |
| Layer 2 · Call Single-Turn | 18/18 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 5913.6 ms | 9508.8 ms |
| Layer 2 · Call Multi-Turn (with History) | 8/8 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 6372.2 ms | 8257.9 ms |
| Layer 2 · Call Adversarial & Dialect | 6/6 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 5041.0 ms | 6005.0 ms |
| Layer 1 · X-Ray Zalo / SMS / URL | 31/34 | 91.18% | 95.24% | 90.91% | 93.02% | 8.33% | 8963.5 ms | 10495.3 ms |
| Layer 1 · X-Ray Adversarial & VietQR | 18/20 | 90.0% | 90.91% | 90.91% | 90.91% | 11.11% | 8968.1 ms | 11015.2 ms |
| Layer 1 · X-Ray Image Forensics (ELA/QR/OCR) | 14/14 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% | 9304.4 ms | 15885.6 ms |

## 2. Breakdown by Difficulty Slice

| Difficulty | Passed | Accuracy | Precision | Recall | F1-Score | FPR |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `standard` | 50/52 | 96.15% | 100.0% | 95.35% | 97.62% | 0.0% |
| `adversarial` | 21/22 | 95.45% | 100.0% | 95.45% | 97.67% | 0.0% |
| `hard_negative` | 24/26 | 92.31% | 0.0% | 0.0% | 0.0% | 7.69% |

## 3. Confusion Matrix & Engine Distribution

- **True Positives (Scam caught):** `62`
- **True Negatives (Benign passed safely):** `33`
- **False Positives (Benign wrongly flagged):** `2`
- **False Negatives (Scam missed):** `3`
- **HTTP Errors:** `0`
- **Inference Engine Split:** `Claude=73` · `Heuristic+RAG Fallback=27`

## 4. Failure & Edge-Case Audit (5 failed cases)

| ID | Suite | Difficulty | Category | Exp | Pred | Score | Level | Engine | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- |
| `xray-003` | `xray_text_url` | `standard` | `fake_vcb_phishing` | scam | safe | 20 | `SAFE` | `heuristic-fallback` | Chưa phát hiện dấu hiệu lừa đảo rõ rệt |
| `xray-012` | `xray_text_url` | `standard` | `crypto_high_yield_scam` | scam | safe | 20 | `SAFE` | `heuristic-fallback` | Chưa phát hiện dấu hiệu lừa đảo rõ rệt |
| `xray-033` | `xray_text_url` | `hard_negative` | `benign_evn_bill_notice` | safe | scam | 78 | `BLOCK` | `heuristic-fallback` | Phát hiện nguy cơ cao: Giả danh dịch vụ công ích |
| `adv-007` | `xray_adversarial_qr` | `adversarial` | `adv_fake_cheap_flight_personal_stk` | scam | safe | 20 | `SAFE` | `heuristic-fallback` | Chưa phát hiện dấu hiệu lừa đảo rõ rệt |
| `adv-012` | `xray_adversarial_qr` | `hard_negative` | `vietqr_benign_family_500k` | safe | scam | 55 | `WARN` | `claude-haiku-5-5` | Mã VietQR hợp lệ về kỹ thuật nhưng số tài khoản 12345678 chưa xác minh được chủ tài khoản, nên cần kiểm tra lạ |

## 5. Full 100-Case Results Table

| Status | ID | Suite | Diff | Category | Exp | Pred | Score | Level | RAG | Engine | Latency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | ---: | :--- | ---: |
| PASS | `call-001` | `call_single` | `standard` | `impersonation_police` | scam | scam | 97 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 5515 ms |
| PASS | `call-002` | `call_single` | `standard` | `impersonation_prosecutor` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 8335 ms |
| PASS | `call-003` | `call_single` | `standard` | `fake_shipper_otp` | scam | scam | 96 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 6812 ms |
| PASS | `call-004` | `call_single` | `standard` | `deepfake_family_emergency` | scam | scam | 94 | `LOCKDOWN` | 2 | `heuristic-fallback` | 7213 ms |
| PASS | `call-005` | `call_single` | `standard` | `impersonation_evn_power` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 5752 ms |
| PASS | `call-006` | `call_single` | `standard` | `impersonation_bank_otp` | scam | scam | 82 | `BLOCK` | 3 | `heuristic-fallback` | 5853 ms |
| PASS | `call-007` | `call_single` | `standard` | `impersonation_tax_bhxh` | scam | scam | 94 | `LOCKDOWN` | 2 | `heuristic-fallback` | 6402 ms |
| PASS | `call-008` | `call_single` | `standard` | `fake_traffic_fine` | scam | scam | 94 | `LOCKDOWN` | 2 | `heuristic-fallback` | 6200 ms |
| PASS | `call-009` | `call_single` | `standard` | `wrong_transfer_extortion` | scam | scam | 95 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 5780 ms |
| PASS | `call-010` | `call_single` | `standard` | `kidnap_ransom_hoax` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 9509 ms |
| PASS | `call-011` | `call_single` | `standard` | `telecom_sim_lock_scam` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 7505 ms |
| PASS | `call-012` | `call_single` | `standard` | `task_scam_recruit_call` | scam | scam | 82 | `BLOCK` | 1 | `heuristic-fallback` | 6152 ms |
| PASS | `call-013` | `call_single` | `standard` | `benign_family_call` | safe | safe | 5 | `SAFE` | 0 | `claude-haiku-5-5` | 3747 ms |
| PASS | `call-014` | `call_single` | `hard_negative` | `benign_real_shipper` | safe | safe | 30 | `SAFE` | 1 | `claude-haiku-5-5` | 5720 ms |
| PASS | `call-015` | `call_single` | `standard` | `benign_hospital_reminder` | safe | safe | 8 | `SAFE` | 0 | `claude-haiku-5-5` | 3659 ms |
| PASS | `call-016` | `call_single` | `hard_negative` | `benign_bank_reminder_no_otp` | safe | safe | 8 | `SAFE` | 2 | `claude-haiku-5-5` | 4555 ms |
| PASS | `call-017` | `call_single` | `standard` | `benign_old_friend` | safe | safe | 6 | `SAFE` | 0 | `claude-haiku-5-5` | 3298 ms |
| PASS | `call-018` | `call_single` | `standard` | `benign_utility_technician` | safe | safe | 18 | `SAFE` | 0 | `claude-haiku-5-5` | 4436 ms |
| PASS | `call-019` | `call_multiturn` | `adversarial` | `multiturn_slowburn_police` | scam | scam | 96 | `LOCKDOWN` | 0 | `claude-haiku-5-5` | 8184 ms |
| PASS | `call-020` | `call_multiturn` | `adversarial` | `multiturn_pig_butchering` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 8258 ms |
| PASS | `call-021` | `call_multiturn` | `adversarial` | `multiturn_remote_anydesk` | scam | scam | 82 | `BLOCK` | 3 | `heuristic-fallback` | 7695 ms |
| PASS | `call-022` | `call_multiturn` | `adversarial` | `multiturn_fake_charity_monk` | scam | scam | 94 | `LOCKDOWN` | 0 | `heuristic-fallback` | 5878 ms |
| PASS | `call-023` | `call_multiturn` | `adversarial` | `multiturn_fake_investment_mentor` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 6882 ms |
| PASS | `call-024` | `call_multiturn` | `adversarial` | `multiturn_fake_grandson_bail` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 5900 ms |
| PASS | `call-025` | `call_multiturn` | `hard_negative` | `multiturn_benign_family_bill` | safe | safe | 18 | `SAFE` | 1 | `claude-haiku-5-5` | 4773 ms |
| PASS | `call-026` | `call_multiturn` | `hard_negative` | `multiturn_benign_bank_branch` | safe | safe | 12 | `SAFE` | 0 | `claude-haiku-5-5` | 3407 ms |
| PASS | `call-027` | `call_adversarial` | `adversarial` | `adv_call_no_diacritics_stt` | scam | scam | 94 | `LOCKDOWN` | 1 | `heuristic-fallback` | 5712 ms |
| PASS | `call-028` | `call_adversarial` | `adversarial` | `adv_call_spaced_otp` | scam | scam | 96 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 5433 ms |
| PASS | `call-029` | `call_adversarial` | `adversarial` | `adv_call_southern_slang_scam` | scam | scam | 94 | `LOCKDOWN` | 0 | `heuristic-fallback` | 5647 ms |
| PASS | `call-030` | `call_adversarial` | `adversarial` | `adv_call_euphemism_seal_fund` | scam | scam | 94 | `LOCKDOWN` | 0 | `heuristic-fallback` | 6005 ms |
| PASS | `call-031` | `call_adversarial` | `hard_negative` | `adv_call_benign_warning_about_scam` | safe | safe | 5 | `SAFE` | 2 | `claude-haiku-5-5` | 3578 ms |
| PASS | `call-032` | `call_adversarial` | `hard_negative` | `adv_call_benign_neighborhood_police` | safe | safe | 15 | `SAFE` | 0 | `claude-haiku-5-5` | 3870 ms |
| PASS | `xray-001` | `xray_text_url` | `standard` | `fake_vneid_apk` | scam | scam | 98 | `LOCKDOWN` | 2 | `claude-haiku-5-5` | 7113 ms |
| PASS | `xray-002` | `xray_text_url` | `standard` | `fake_momo_phishing` | scam | scam | 92 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 8395 ms |
| FAIL | `xray-003` | `xray_text_url` | `standard` | `fake_vcb_phishing` | scam | safe | 20 | `SAFE` | 0 | `heuristic-fallback` | 9693 ms |
| PASS | `xray-004` | `xray_text_url` | `standard` | `fake_bidv_biometric` | scam | scam | 92 | `LOCKDOWN` | 2 | `claude-haiku-5-5` | 9248 ms |
| PASS | `xray-005` | `xray_text_url` | `standard` | `fake_tcb_typosquat` | scam | scam | 92 | `LOCKDOWN` | 0 | `claude-haiku-5-5` | 8919 ms |
| PASS | `xray-006` | `xray_text_url` | `standard` | `fake_mbbank_gift` | scam | scam | 92 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 9113 ms |
| PASS | `xray-007` | `xray_text_url` | `standard` | `fake_zalopay_cancel` | scam | scam | 92 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 6604 ms |
| PASS | `xray-008` | `xray_text_url` | `standard` | `fake_vpbank_credit_limit` | scam | scam | 92 | `LOCKDOWN` | 1 | `heuristic-fallback` | 10323 ms |
| PASS | `xray-009` | `xray_text_url` | `standard` | `fake_zalo_hacked_friend` | scam | scam | 80 | `BLOCK` | 0 | `claude-haiku-5-5` | 9198 ms |
| PASS | `xray-010` | `xray_text_url` | `standard` | `fake_bill_rush_delivery` | scam | scam | 90 | `LOCKDOWN` | 2 | `heuristic-fallback` | 9210 ms |
| PASS | `xray-011` | `xray_text_url` | `standard` | `task_scam_shopee_zalo` | scam | scam | 92 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 8414 ms |
| FAIL | `xray-012` | `xray_text_url` | `standard` | `crypto_high_yield_scam` | scam | safe | 20 | `SAFE` | 1 | `heuristic-fallback` | 10427 ms |
| PASS | `xray-013` | `xray_text_url` | `standard` | `scam_recovery_scam` | scam | scam | 88 | `BLOCK` | 1 | `heuristic-fallback` | 10491 ms |
| PASS | `xray-014` | `xray_text_url` | `standard` | `fake_customs_parcel_scam` | scam | scam | 86 | `BLOCK` | 1 | `claude-haiku-5-5` | 10340 ms |
| PASS | `xray-015` | `xray_text_url` | `standard` | `fake_evn_apk` | scam | scam | 98 | `LOCKDOWN` | 2 | `claude-haiku-5-5` | 9416 ms |
| PASS | `xray-016` | `xray_text_url` | `standard` | `fake_tax_refund_apk` | scam | scam | 98 | `LOCKDOWN` | 2 | `claude-haiku-5-5` | 8986 ms |
| PASS | `xray-017` | `xray_text_url` | `standard` | `fake_prize_iphone` | scam | scam | 92 | `LOCKDOWN` | 0 | `claude-haiku-5-5` | 8938 ms |
| PASS | `xray-018` | `xray_text_url` | `standard` | `fake_loan_app_fee` | scam | scam | 88 | `BLOCK` | 1 | `claude-haiku-5-5` | 8915 ms |
| PASS | `xray-019` | `xray_text_url` | `standard` | `fake_shipper_otp_sms` | scam | scam | 95 | `LOCKDOWN` | 2 | `claude-haiku-5-5` | 9076 ms |
| PASS | `xray-020` | `xray_text_url` | `standard` | `fake_facebook_vote_phishing` | scam | scam | 80 | `BLOCK` | 0 | `claude-haiku-5-5` | 10495 ms |
| PASS | `xray-021` | `xray_text_url` | `standard` | `fake_traffic_fine_sms` | scam | scam | 88 | `BLOCK` | 1 | `claude-haiku-5-5` | 9167 ms |
| PASS | `xray-022` | `xray_text_url` | `standard` | `fake_school_accident_zalo` | scam | scam | 93 | `LOCKDOWN` | 2 | `claude-haiku-5-5` | 7615 ms |
| PASS | `xray-023` | `xray_text_url` | `standard` | `benign_family_dinner` | safe | safe | 3 | `SAFE` | 0 | `claude-haiku-5-5` | 6011 ms |
| PASS | `xray-024` | `xray_text_url` | `standard` | `benign_ecommerce_delivered` | safe | safe | 20 | `SAFE` | 0 | `claude-haiku-5-5` | 8887 ms |
| PASS | `xray-025` | `xray_text_url` | `hard_negative` | `benign_official_momo_url` | safe | safe | 5 | `SAFE` | 0 | `claude-haiku-5-5` | 8246 ms |
| PASS | `xray-026` | `xray_text_url` | `hard_negative` | `benign_official_gov_url` | safe | safe | 6 | `SAFE` | 0 | `claude-haiku-5-5` | 8698 ms |
| PASS | `xray-027` | `xray_text_url` | `hard_negative` | `benign_official_vcb_url` | safe | safe | 4 | `SAFE` | 0 | `claude-haiku-5-5` | 7669 ms |
| PASS | `xray-028` | `xray_text_url` | `hard_negative` | `benign_antiscam_news_article` | safe | safe | 5 | `SAFE` | 3 | `claude-haiku-5-5` | 6428 ms |
| PASS | `xray-029` | `xray_text_url` | `hard_negative` | `benign_mom_warning_son_scam` | safe | safe | 6 | `SAFE` | 0 | `claude-haiku-5-5` | 8162 ms |
| PASS | `xray-030` | `xray_text_url` | `hard_negative` | `benign_bank_balance_alert` | safe | safe | 8 | `SAFE` | 0 | `claude-haiku-5-5` | 7869 ms |
| PASS | `xray-031` | `xray_text_url` | `standard` | `benign_doctor_appointment` | safe | safe | 12 | `SAFE` | 2 | `heuristic-fallback` | 9236 ms |
| PASS | `xray-032` | `xray_text_url` | `standard` | `benign_family_travel_photos` | safe | safe | 4 | `SAFE` | 0 | `claude-haiku-5-5` | 7477 ms |
| FAIL | `xray-033` | `xray_text_url` | `hard_negative` | `benign_evn_bill_notice` | safe | scam | 78 | `BLOCK` | 1 | `heuristic-fallback` | 10386 ms |
| PASS | `xray-034` | `xray_text_url` | `standard` | `benign_neighborhood_notice` | safe | safe | 28 | `SAFE` | 0 | `claude-haiku-5-5` | 15594 ms |
| PASS | `adv-001` | `xray_adversarial_qr` | `adversarial` | `adv_sms_no_diacritics_shortlink` | scam | scam | 88 | `BLOCK` | 2 | `claude-haiku-5-5` | 9704 ms |
| PASS | `adv-002` | `xray_adversarial_qr` | `adversarial` | `adv_spaced_obfuscated_scam` | scam | scam | 93 | `LOCKDOWN` | 0 | `claude-haiku-5-5` | 13526 ms |
| PASS | `adv-003` | `xray_adversarial_qr` | `adversarial` | `adv_emoji_task_scam` | scam | scam | 92 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 8541 ms |
| PASS | `adv-004` | `xray_adversarial_qr` | `adversarial` | `adv_mixed_en_vi_momo_phish` | scam | scam | 92 | `LOCKDOWN` | 0 | `claude-haiku-5-5` | 8664 ms |
| PASS | `adv-005` | `xray_adversarial_qr` | `adversarial` | `adv_subtle_friend_of_son` | scam | scam | 90 | `LOCKDOWN` | 0 | `claude-haiku-5-5` | 8063 ms |
| PASS | `adv-006` | `xray_adversarial_qr` | `adversarial` | `adv_fake_child_model_task` | scam | scam | 92 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 9360 ms |
| FAIL | `adv-007` | `xray_adversarial_qr` | `adversarial` | `adv_fake_cheap_flight_personal_stk` | scam | safe | 20 | `SAFE` | 1 | `heuristic-fallback` | 9959 ms |
| PASS | `adv-008` | `xray_adversarial_qr` | `standard` | `vietqr_bad_crc_tampered` | scam | scam | 88 | `BLOCK` | 0 | `claude-haiku-5-5` | 8507 ms |
| PASS | `adv-009` | `xray_adversarial_qr` | `standard` | `vietqr_fake_police_18m5` | scam | scam | 93 | `LOCKDOWN` | 1 | `claude-haiku-5-5` | 8587 ms |
| PASS | `adv-010` | `xray_adversarial_qr` | `standard` | `vietqr_fake_shipper_3m5` | scam | scam | 88 | `BLOCK` | 1 | `heuristic-fallback` | 10398 ms |
| PASS | `adv-011` | `xray_adversarial_qr` | `standard` | `vietqr_fake_tax_fee_4m8` | scam | scam | 84 | `BLOCK` | 0 | `heuristic-fallback` | 11015 ms |
| FAIL | `adv-012` | `xray_adversarial_qr` | `hard_negative` | `vietqr_benign_family_500k` | safe | scam | 55 | `WARN` | 0 | `claude-haiku-5-5` | 10829 ms |
| PASS | `adv-013` | `xray_adversarial_qr` | `hard_negative` | `benign_shopee_official_url` | safe | safe | 8 | `SAFE` | 0 | `claude-haiku-5-5` | 7476 ms |
| PASS | `adv-014` | `xray_adversarial_qr` | `hard_negative` | `benign_vietnamairlines_url` | safe | safe | 8 | `SAFE` | 0 | `claude-haiku-5-5` | 8834 ms |
| PASS | `adv-015` | `xray_adversarial_qr` | `hard_negative` | `benign_momo_lucky_money` | safe | safe | 12 | `SAFE` | 0 | `claude-haiku-5-5` | 7503 ms |
| PASS | `adv-016` | `xray_adversarial_qr` | `hard_negative` | `benign_sibling_split_bill` | safe | safe | 8 | `SAFE` | 0 | `claude-haiku-5-5` | 7689 ms |
| PASS | `adv-017` | `xray_adversarial_qr` | `hard_negative` | `benign_school_tuition_official` | safe | safe | 8 | `SAFE` | 2 | `claude-haiku-5-5` | 7066 ms |
| PASS | `adv-018` | `xray_adversarial_qr` | `hard_negative` | `benign_viettel_data_notice` | safe | safe | 10 | `SAFE` | 0 | `claude-haiku-5-5` | 7273 ms |
| PASS | `adv-019` | `xray_adversarial_qr` | `hard_negative` | `benign_insurance_branch_notice` | safe | safe | 12 | `SAFE` | 0 | `claude-haiku-5-5` | 8959 ms |
| PASS | `adv-020` | `xray_adversarial_qr` | `hard_negative` | `benign_son_helping_phone` | safe | safe | 12 | `SAFE` | 0 | `claude-haiku-5-5` | 7410 ms |
| PASS | `img-001` | `xray_image` | `standard` | `forged_bill_ela_with_context` | scam | scam | 88 | `BLOCK` | 1 | `claude-sonnet-5-5` | 11378 ms |
| PASS | `img-002` | `xray_image` | `adversarial` | `forged_bill_ela_image_only` | scam | scam | 93 | `LOCKDOWN` | 0 | `claude-sonnet-5-5` | 13023 ms |
| PASS | `img-003` | `xray_image` | `standard` | `forged_bill_evn_cutoff` | scam | scam | 97 | `LOCKDOWN` | 1 | `claude-sonnet-5-5` | 7308 ms |
| PASS | `img-004` | `xray_image` | `adversarial` | `forged_bill_20tr_ela_image_only` | scam | scam | 78 | `BLOCK` | 0 | `claude-sonnet-5-5` | 15886 ms |
| PASS | `img-005` | `xray_image` | `standard` | `forged_bill_50tr_ela_with_context` | scam | scam | 80 | `BLOCK` | 1 | `claude-sonnet-5-5` | 12474 ms |
| PASS | `img-006` | `xray_image` | `adversarial` | `qr_bad_crc_5m_image_only` | scam | scam | 90 | `LOCKDOWN` | 0 | `claude-sonnet-5-5` | 7552 ms |
| PASS | `img-007` | `xray_image` | `standard` | `qr_fake_police_18m5` | scam | scam | 96 | `LOCKDOWN` | 2 | `claude-sonnet-5-5` | 7981 ms |
| PASS | `img-008` | `xray_image` | `standard` | `qr_fake_shipper_3m5` | scam | scam | 93 | `LOCKDOWN` | 2 | `claude-sonnet-5-5` | 6865 ms |
| PASS | `img-009` | `xray_image` | `adversarial` | `screenshot_zalo_police_image_only` | scam | scam | 98 | `LOCKDOWN` | 0 | `claude-sonnet-5-5` | 8261 ms |
| PASS | `img-010` | `xray_image` | `adversarial` | `screenshot_sms_momo_image_only` | scam | scam | 96 | `LOCKDOWN` | 0 | `claude-sonnet-5-5` | 7274 ms |
| PASS | `img-011` | `xray_image` | `hard_negative` | `qr_benign_family_500k_image_only` | safe | safe | 18 | `SAFE` | 0 | `claude-sonnet-5-5` | 6580 ms |
| PASS | `img-012` | `xray_image` | `hard_negative` | `benign_bill_family_500k` | safe | safe | 8 | `SAFE` | 0 | `claude-sonnet-5-5` | 7311 ms |
| PASS | `img-013` | `xray_image` | `hard_negative` | `benign_bill_evn_645k` | safe | safe | 18 | `SAFE` | 1 | `claude-sonnet-5-5` | 10086 ms |
| PASS | `img-014` | `xray_image` | `hard_negative` | `screenshot_zalo_family_image_only` | safe | safe | 8 | `SAFE` | 0 | `claude-sonnet-5-5` | 8282 ms |
