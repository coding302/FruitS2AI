# ============================================================
# FRUIT QUALITY GPT ANALYZER - Azure OpenAI
# ============================================================

import os
import pandas as pd
from typing import Optional
from openai import AzureOpenAI
from azure.core.exceptions import HttpResponseError
from config import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT,
    AZURE_OPENAI_API_VERSION
)


class FruitQualityGPTAnalyzer:
    """Azure OpenAI analyst for fruit quality insights."""
    
    def __init__(self):
        self.api_key = AZURE_OPENAI_API_KEY
        self.endpoint = AZURE_OPENAI_ENDPOINT
        self.deployment_name = AZURE_OPENAI_DEPLOYMENT
        self.api_version = AZURE_OPENAI_API_VERSION
        self.client = None
        try:
            self.client = AzureOpenAI(
                api_key=self.api_key,
                api_version=self.api_version,
                azure_endpoint=self.endpoint.rstrip("/"),
            )
        except Exception:
            self.client = None

    def is_available(self) -> bool:
        return self.client is not None

    def analyze_data(self, df: pd.DataFrame, question: str) -> str:
        """Analyze detection results using GPT-4o with enhanced data understanding."""
        if not self.is_available():
            return "Azure OpenAI service is not configured."
        if df is None or df.empty:
            return "No data available. Run detection first to populate results."

        # Build comprehensive data summary
        try:
            cols = df.columns.tolist()
            ft_col = "fruit_type" if "fruit_type" in cols else (cols[0] if cols else "")
            q_col = "quality" if "quality" in cols else (cols[1] if len(cols) > 1 else "")
            conf_col = "ml_confidence" if "ml_confidence" in cols else None

            # Enhanced summary with statistics
            summary_parts = [f"Dataset: {len(df)} fruits detected"]
            
            if ft_col and ft_col in df.columns:
                type_counts = df[ft_col].value_counts().to_dict()
                summary_parts.append(f"Fruit types: {type_counts}")
                
            if q_col and q_col in df.columns:
                quality_counts = df[q_col].value_counts().to_dict()
                summary_parts.append(f"Quality distribution: {quality_counts}")
                
            if conf_col and conf_col in df.columns and pd.api.types.is_numeric_dtype(df[conf_col]):
                conf_mean = df[conf_col].mean()
                conf_min = df[conf_col].min()
                conf_max = df[conf_col].max()
                summary_parts.append(f"Confidence scores: mean={conf_mean:.2f}, min={conf_min:.2f}, max={conf_max:.2f}")

            summary = ". ".join(summary_parts) + "."
            
            # Sample data with relevant columns
            sample_cols = [c for c in [ft_col, q_col, conf_col] if c and c in df.columns]
            if not sample_cols:
                sample_cols = cols[:5]  # Fallback to first 5 columns
                
            sample_df = df[sample_cols].head(15)
            sample = sample_df.to_string(index=False)
            
        except Exception as e:
            # Fallback to basic summary
            sample = str(df.head(10))
            summary = f"Dataset containing {len(df)} entries."

        prompt = f"""You are an expert fruit quality analyst with deep expertise in agricultural data analysis and quality control systems.

    CONTEXT:
    You are analyzing results from an automated fruit detection system that identifies fruit types, assesses their quality condition, and provides confidence scores for each detection.

    AVAILABLE DATA:
    {summary}

    SAMPLE OF RESULTS (first 15 entries):
    {sample}

    USER QUESTION:
    {question or "Provide a comprehensive analysis of the detection results."}

    INSTRUCTIONS:
    1. Answer in the same language as the user's question. in a professional and structured manner
    2. Base your analysis strictly on the provided data (do not invent numbers)
    3. If the question concerns:
    - Distribution/statistics: provide percentages and comparisons
    - Quality issues: identify main problems and trends
    - Recommendations: be specific and actionable
    - Patterns: analyze trends in the data
    4. Use precise numbers when available
    5. Structure your response clearly (use paragraphs, avoid bullet points unless necessary)
    6. Be concise but complete (200-400 words maximum)
    7. If data is missing to answer fully, mention it explicitly

    Focus on delivering actionable insights that help understand fruit quality patterns and detection system performance.

    ANALYSIS:"""

        try:
            if self.client is None:
                return "Error: unable to connect to Azure OpenAI."

            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert analyst in fruit quality assessment and agricultural data interpretation. "
                        "You provide accurate, data-driven analyses in professional French."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Balance between creativity and precision
                max_tokens=800,   # Sufficient for detailed analysis
                top_p=0.9
            )

            answer = response.choices[0].message.content.strip()
            
            # Validate response
            if not answer or len(answer) < 50:
                return "The analysis could not be generated properly. Please try again."
                
            return answer

        except Exception as e:
            return f"Error during GPT analysis: {str(e)}"

    def suggest_questions(self) -> list:
        return [
            "Quelle est la tendance générale de la qualité ?",
            "Quels fruits présentent le plus de risques de pourriture ?",
            "Analyse la fiabilité des détections (confidence).",
            "Donne moi 3 recommandations pour optimiser le stock.",
        ]
