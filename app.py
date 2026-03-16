import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="freq-power グラフ", layout="wide")

st.title("1次調整力グラフ表示ツール")
st.write("CSVファイルを選択し、timesiftを指定して実行してください。")

uploaded_file = st.file_uploader(
    "CSVファイルを選択してください",
    type=["csv"]
)

timesift = st.selectbox(
    "timesift（秒）を選択してください",
    options=[1, 2, 3, 4, 5],
    index=0
)

run_button = st.button("実行")

if run_button:
    if uploaded_file is None:
        st.error("先にCSVファイルを選択してください。")
    else:
        try:
            df = pd.read_csv(
                uploaded_file,
                header=None,
                names=["date", "time", "power", "freq"],
                encoding="utf-8"
            )

            df["power"] = pd.to_numeric(df["power"], errors="coerce")
            df["freq"] = pd.to_numeric(df["freq"], errors="coerce")

            df["datetime"] = pd.to_datetime(
                df["date"].astype(str) + " " + df["time"].astype(str),
                errors="coerce"
            )

            first_freq = df["freq"].dropna().iloc[0]
            base_freq = int(round(first_freq))
            base_freq = 50 if base_freq < 55 else 60

            x_min = base_freq - 0.2
            x_max = base_freq + 0.2

            df["freq_hosei"] = df["freq"].shift(timesift)

            valid_data = (
                df[["datetime", "freq_hosei", "power"]]
                .replace([np.inf, -np.inf], np.nan)
                .dropna()
            )

            if len(valid_data) < 2:
                st.error("有効なデータが不足しているため、グラフを作成できません。")
            else:
                x = valid_data["freq_hosei"]
                y = valid_data["power"]

                slope, intercept = np.polyfit(x, y, 1)

                sorted_idx = np.argsort(x.values)
                x_sorted = x.values[sorted_idx]
                y_fit_sorted = slope * x_sorted + intercept

                fig, ax = plt.subplots(figsize=(10, 6))
                ax.scatter(x, y, alpha=0.6, label="data")
                ax.plot(
                    x_sorted,
                    y_fit_sorted,
                    color="orange",
                    label=f"y = {slope:.2f}x + {intercept:.2f}"
                )

                ax.axvline(x=base_freq, color="gray", linestyle="--", label=f"x={base_freq}")
                ax.set_xlim(x_min, x_max)

                y_margin = (y.max() - y.min()) * 0.05 if y.max() != y.min() else 1
                ax.set_ylim(y.min() - y_margin, y.max() + y_margin)

                ax.set_title(f"freq vs power_hosei (center: {base_freq}Hz)")
                ax.set_xlabel("freq_hosei")
                ax.set_ylabel("power")
                ax.grid(True)
                ax.legend()

                st.pyplot(fig)
                st.success(
                    f"グラフを表示しました。中心周波数: {base_freq}Hz、表示範囲: {x_min:.1f}～{x_max:.1f}Hz"
                )

                with st.expander("回帰計算対象データ確認"):
                    st.dataframe(valid_data)

        except Exception as e:
            st.error(f"エラーが発生しました: {e}")