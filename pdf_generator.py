# ============================================================
# PROFESSIONAL PDF GENERATOR - FruitMaster Reports
# ============================================================

import os
import io
from datetime import datetime
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage, KeepTogether
)
from reportlab.pdfgen import canvas
import pandas as pd


class ProfessionalPDFGenerator:
    """Generate professional PDF reports for FruitMaster analysis results."""
    
    # Azure color scheme
    AZURE_BLUE = colors.HexColor("#0078d4")
    AZURE_DARK = colors.HexColor("#005a9e")
    AZURE_LIGHT = colors.HexColor("#50e6ff")
    SUCCESS_GREEN = colors.HexColor("#107c10")
    WARNING_ORANGE = colors.HexColor("#ffb900")
    ERROR_RED = colors.HexColor("#d13438")
    NEUTRAL_GRAY = colors.HexColor("#605e5c")
    
    def __init__(self):
        self.width, self.height = A4
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for PDF."""
        # Title style
        if 'CustomTitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=self.AZURE_BLUE,
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            ))
        
        # Section header style
        if 'SectionHeader' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='SectionHeader',
                parent=self.styles['Heading2'],
                fontSize=16,
                textColor=self.AZURE_DARK,
                spaceAfter=12,
                spaceBefore=20,
                fontName='Helvetica-Bold',
                borderColor=self.AZURE_BLUE,
                borderWidth=1,
                borderPadding=8,
                backColor=colors.HexColor("#f0f8ff")
            ))
        
        # Body text style
        if 'BodyText' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='BodyText',
                parent=self.styles['Normal'],
                fontSize=11,
                spaceAfter=12,
                alignment=TA_JUSTIFY,
                leading=16
            ))
        
        # Subtitle style
        if 'Subtitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Subtitle',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=self.NEUTRAL_GRAY,
                spaceAfter=20,
                alignment=TA_CENTER,
                fontName='Helvetica-Oblique'
            ))
    
    def _header_footer(self, canvas, doc):
        """Add header and footer to each page."""
        canvas.saveState()
        
        # Header
        canvas.setFont('Helvetica-Bold', 16)
        canvas.setFillColor(self.AZURE_BLUE)
        canvas.drawString(inch, self.height - 0.5 * inch, "FruitMaster")
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(self.NEUTRAL_GRAY)
        canvas.drawString(inch, self.height - 0.7 * inch, "Azure AI Detection Suite - Professional Report")
        
        # Logo placeholder (emoji as text)
        canvas.setFont('Helvetica', 20)
        canvas.drawString(self.width - 1.5 * inch, self.height - 0.6 * inch, "🍎")
        
        # Footer
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(self.NEUTRAL_GRAY)
        footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        canvas.drawString(inch, 0.5 * inch, footer_text)
        canvas.drawRightString(self.width - inch, 0.5 * inch, f"Page {doc.page}")
        
        canvas.restoreState()
    
    def generate_analysis_report(self, 
                                 output_path: str,
                                 gpt_analysis: str,
                                 df: pd.DataFrame = None,
                                 question: str = None) -> bool:
        """
        Generate a professional PDF report from GPT analysis.
        
        Args:
            output_path: Path where PDF will be saved
            gpt_analysis: The expert analysis text
            df: DataFrame with detection results (optional)
            question: User's question (optional)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=inch,
                leftMargin=inch,
                topMargin=1.2 * inch,
                bottomMargin=inch
            )
            
            # Build content
            story = []
            
            # Title
            story.append(Paragraph("Rapport d'Analyse Qualité", self.styles['CustomTitle']))
            story.append(Paragraph("FruitMaster Enterprise - Analyse IA", self.styles['Subtitle']))
            story.append(Spacer(1, 0.3 * inch))
            
            # Executive Summary
            story.append(Paragraph("📊 Résumé Exécutif", self.styles['SectionHeader']))
            if df is not None and not df.empty:
                summary_text = self._generate_executive_summary(df)
                story.append(Paragraph(summary_text, self.styles['BodyText']))
            else:
                story.append(Paragraph("Analyse basée sur les données de détection récentes.", self.styles['BodyText']))
            story.append(Spacer(1, 0.2 * inch))
            
            # Question (if provided)
            if question:
                story.append(Paragraph("❓ Question Analysée", self.styles['SectionHeader']))
                story.append(Paragraph(f"<i>{question}</i>", self.styles['BodyText']))
                story.append(Spacer(1, 0.2 * inch))
            
            # GPT Analysis
            story.append(Paragraph("🧠 Analyse Experte", self.styles['SectionHeader']))
            
            # Format GPT analysis with proper paragraphs
            analysis_paragraphs = gpt_analysis.split('\n\n')
            for para in analysis_paragraphs:
                if para.strip():
                    # Clean up the text
                    cleaned = para.strip().replace('\n', ' ')
                    story.append(Paragraph(cleaned, self.styles['BodyText']))
            
            story.append(Spacer(1, 0.3 * inch))
            
            # Statistics table (if DataFrame provided)
            if df is not None and not df.empty:
                story.append(Paragraph("📈 Statistiques Détaillées", self.styles['SectionHeader']))
                stats_table = self._create_statistics_table(df)
                if stats_table:
                    story.append(stats_table)
                    story.append(Spacer(1, 0.2 * inch))
            
            # Quality distribution table
            if df is not None and not df.empty and 'quality' in df.columns:
                story.append(Paragraph("🔍 Distribution de Qualité", self.styles['SectionHeader']))
                quality_table = self._create_quality_table(df)
                if quality_table:
                    story.append(quality_table)
                    story.append(Spacer(1, 0.2 * inch))
            
            # Recommendations section
            story.append(Paragraph("💡 Recommandations", self.styles['SectionHeader']))
            recommendations = self._extract_recommendations(gpt_analysis)
            story.append(Paragraph(recommendations, self.styles['BodyText']))
            
            # Build PDF
            doc.build(story, onFirstPage=self._header_footer, onLaterPages=self._header_footer)
            
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {str(e)}")
            return False
    
    def _generate_executive_summary(self, df: pd.DataFrame) -> str:
        """Generate executive summary from DataFrame."""
        try:
            total = len(df)
            summary_parts = [f"<b>Nombre total de fruits analysés :</b> {total}"]
            
            # Quality breakdown
            if 'quality' in df.columns:
                fresh_count = len(df[df['quality'].isin(['Fresh', 'Good'])])
                defect_count = len(df[df['quality'].isin(['Rotten', 'Spoiled', 'Moldy', 'Bruised'])])
                fresh_pct = (fresh_count / total * 100) if total > 0 else 0
                
                summary_parts.append(f"<b>Taux de fraîcheur :</b> {fresh_pct:.1f}% ({fresh_count}/{total})")
                summary_parts.append(f"<b>Défauts détectés :</b> {defect_count} fruits")
            
            # Fruit types
            if 'fruit_type' in df.columns:
                types = df['fruit_type'].value_counts()
                top_fruit = types.index[0] if len(types) > 0 else "N/A"
                summary_parts.append(f"<b>Type principal :</b> {top_fruit}")
            
            # Confidence
            if 'ml_confidence' in df.columns:
                avg_conf = df['ml_confidence'].mean()
                summary_parts.append(f"<b>Confiance moyenne :</b> {avg_conf:.1f}%")
            
            return "<br/>".join(summary_parts)
            
        except Exception:
            return "Statistiques indisponibles."
    
    def _create_statistics_table(self, df: pd.DataFrame):
        """Create statistics table."""
        try:
            data = [['Métrique', 'Valeur']]
            
            data.append(['Total fruits', str(len(df))])
            
            if 'fruit_type' in df.columns:
                types_count = df['fruit_type'].nunique()
                data.append(['Types différents', str(types_count)])
            
            if 'ml_confidence' in df.columns:
                avg_conf = df['ml_confidence'].mean()
                min_conf = df['ml_confidence'].min()
                max_conf = df['ml_confidence'].max()
                data.append(['Confiance moyenne', f"{avg_conf:.1f}%"])
                data.append(['Confiance min/max', f"{min_conf:.1f}% / {max_conf:.1f}%"])
            
            table = Table(data, colWidths=[3 * inch, 2 * inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.AZURE_BLUE),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")])
            ]))
            
            return table
            
        except Exception:
            return None
    
    def _create_quality_table(self, df: pd.DataFrame):
        """Create quality distribution table."""
        try:
            quality_counts = df['quality'].value_counts()
            total = len(df)
            
            data = [['Qualité', 'Nombre', 'Pourcentage']]
            
            for quality, count in quality_counts.items():
                pct = (count / total * 100) if total > 0 else 0
                data.append([str(quality), str(count), f"{pct:.1f}%"])
            
            table = Table(data, colWidths=[2 * inch, 1.5 * inch, 1.5 * inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.AZURE_DARK),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")])
            ]))
            
            return table
            
        except Exception:
            return None
    
    def _extract_recommendations(self, analysis: str) -> str:
        """Extract or generate recommendations from analysis."""
        # Look for recommendations in the analysis
        if "recommand" in analysis.lower():
            # Find the recommendations section
            lines = analysis.split('\n')
            rec_lines = []
            in_rec_section = False
            
            for line in lines:
                if "recommand" in line.lower():
                    in_rec_section = True
                if in_rec_section:
                    rec_lines.append(line)
            
            if rec_lines:
                return "<br/>".join(rec_lines)
        
        # Default recommendations
        return """
        <b>Recommandations générales :</b><br/>
        • Examiner les fruits avec des scores de confiance faibles pour validation manuelle<br/>
        • Prioriser le traitement des fruits classés comme défectueux<br/>
        • Analyser les tendances sur plusieurs lots pour identifier les problèmes récurrents<br/>
        • Maintenir une calibration régulière du système de détection
        """
