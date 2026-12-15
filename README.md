# ChemSim — Virtual Chemical Engineering Laboratory

A beginner-friendly, interactive Streamlit portfolio project with:
- First-order reaction kinetics and Arrhenius temperature dependence
- Water-quality measurement screening report
- Illustrative industrial process performance model
- CSV upload, charts, descriptive statistics and downloads

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy for free
1. Push `app.py` and `requirements.txt` to a public GitHub repository.
2. Sign in at https://share.streamlit.io/ using GitHub.
3. Choose **Create app**, select your repository and branch (`main`).
4. Set the main file path to `app.py`.
5. Click **Deploy**.

## Important scientific limitations
This project is for education. The reaction simulator uses assumed kinetic parameters;
the industrial process simulator is a made-up illustrative response model; and the
water-quality report uses project screening references rather than a full regulatory
or drinking-water safety assessment. Do not use these models to operate real equipment
or certify water as safe.
