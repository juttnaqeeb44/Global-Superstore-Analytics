

# ==========================================
# DOWNLOAD DATASET
# ==========================================

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Dataset",
    data=csv,
    file_name="Global_Superstore_Filtered.csv",
    mime="text/csv",
    use_container_width=True
)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#8293AE; padding:15px;">
        🌎 Global Superstore Analytics Dashboard
        <br>
        Business Intelligence | Data Analytics | Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
