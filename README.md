# Cyber Escape

A timed, English-language escape room. Clear three randomized locks before time or attempts run out.

## Run locally

```sh
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Publish on Streamlit Community Cloud

Upload `streamlit_app.py`, `requirements.txt`, and `.streamlit/config.toml` to a GitHub repository. In Streamlit Community Cloud select the repository, branch `main`, and entry point `streamlit_app.py`. Open the deployed page in a private browser window to check that classmates can play.

## How the code works

- **Difficulty｜難度** — `MODES` assigns each difficulty a time limit and a shared attempt limit. ／ `MODES` 為每個難度設定秒數與共用答錯次數。
- **Puzzle generation｜產生謎題** — `new_mission()` generates a number sequence, a reversed word, and a symbol-to-digit code. ／ 每次開局都會產生數列、反向單字和符號轉數字三種謎題。
- **Game state｜遊戲進度** — `st.session_state` keeps the current lock, score, and remaining attempts during page updates. ／ 頁面更新時，遊戲會保留關卡、分數和剩餘次數。
- **Timing and scoring｜倒數與計分** — `play()` checks the deadline. Each solved lock earns 100 points, or 75 if a hint was revealed. Escape adds one point per whole second left. ／ 進行中會檢查時限。每關答對得 100 分，使用提示得 75 分，逃脫時每剩一整秒再加 1 分。
- **Replay｜重玩** — Play again resets the mission and lets the player choose a new difficulty. ／ 按下 Play again 會重設任務並回到難度選擇。
