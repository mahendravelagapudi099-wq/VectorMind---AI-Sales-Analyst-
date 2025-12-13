"""
Report Agent - Enhanced Version
Automatically generates professional sales reports in PDF format
with improved executive summary formatting and trend analysis
"""

import re
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

logger = logging.getLogger(__name__)

# Brand Constants
BRAND_COLOR = colors.HexColor('#1f4788')
ACCENT_COLOR = colors.HexColor('#e8f0f8')
TEXT_COLOR = colors.HexColor('#2c3e50')
LIGHT_GREY = colors.HexColor('#f8f9fa')
BORDER_GREY = colors.HexColor('#dddddd')


class ReportAgent:
    """Automated report generation agent with enhanced formatting"""
    
    def __init__(self, reports_dir: str = "./reports"):
        """Initialize Report Agent"""
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Initialize custom paragraph styles for professional layout"""
        
        # Cover page title
        self.cover_title = ParagraphStyle(
            'CoverTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=BRAND_COLOR,
            alignment=TA_CENTER,
            spaceAfter=20,
            fontName='Helvetica-Bold',
            leading=34
        )
        
        # Cover subtitle
        self.cover_subtitle = ParagraphStyle(
            'CoverSubtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=TEXT_COLOR,
            alignment=TA_CENTER,
            spaceAfter=10,
            fontName='Helvetica-Oblique'
        )
        
        # Section headers
        self.section_header = ParagraphStyle(
            'SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=BRAND_COLOR,
            spaceBefore=24,
            spaceAfter=12,
            fontName='Helvetica-Bold',
            borderWidth=0,
            borderPadding=8,
            leading=20
        )
        
        # Subsection headers
        self.subsection_header = ParagraphStyle(
            'SubsectionHeader',
            parent=self.styles['Heading3'],
            fontSize=13,
            textColor=BRAND_COLOR,
            spaceBefore=16,
            spaceAfter=8,
            fontName='Helvetica-Bold'
        )
        
        # Body text - justified for professional look
        self.body_text = ParagraphStyle(
            'BodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=TEXT_COLOR,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=14,
            fontName='Helvetica'
        )
        
        # Highlight box for key insights
        self.highlight_box = ParagraphStyle(
            'HighlightBox',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=BRAND_COLOR,
            backColor=ACCENT_COLOR,
            borderWidth=1,
            borderColor=BRAND_COLOR,
            borderPadding=12,
            # Indent text so border + padding fits in column
            leftIndent=14,
            rightIndent=14,
            spaceAfter=16,
            leading=14
        )
        
        # Company info footer
        self.footer_style = ParagraphStyle(
            'Footer',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.grey,
            alignment=TA_CENTER
        )

    def _add_header_footer(self, canvas, doc):
        """Add professional header and footer to each page"""
        canvas.saveState()
        
        # Footer - Page number and date
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.grey)
        
        page_num = canvas.getPageNumber()
        
        # Left: Company name
        canvas.drawString(50, 20, "VectorMind Analytics | Confidential")
        
        # Center: Generation date
        canvas.drawCentredString(
            A4[0] / 2.0,
            20,
            datetime.now().strftime('%B %d, %Y')
        )
        
        # Right: Page number
        canvas.drawRightString(A4[0] - 50, 20, f"Page {page_num}")
        
        canvas.restoreState()

    def _format_currency(self, value: float) -> str:
        """Format currency values consistently"""
        if value >= 1_000_000:
            return f"${value/1_000_000:.2f}M"
        elif value >= 1_000:
            return f"${value/1_000:.1f}K"
        return f"${value:,.2f}"

    def _get_trend_indicator(self, current: float, previous: Optional[float] = None) -> str:
        """Get trend arrow and percentage"""
        if previous is None or previous == 0:
            return "→ N/A"
        
        change = ((current - previous) / previous) * 100
        
        if change > 5:
            return f"↑ {change:.1f}%"
        elif change < -5:
            return f"↓ {abs(change):.1f}%"
        else:
            return f"→ {change:.1f}%"

    def _get_status_indicator(self, current: float, previous: Optional[float] = None) -> str:
        """Get status emoji based on performance"""
        if previous is None or previous == 0:
            return "🟡 N/A"
        
        change = ((current - previous) / previous) * 100
        
        if change > 10:
            return "🟢 Strong"
        elif change > 0:
            return "🟡 Good"
        elif change > -10:
            return "🟠 Watch"
        else:
            return "🔴 Concern"

    def _build_professional_table(self, data: List[List], col_widths: List[float], 
                                  has_header: bool = True) -> Table:
        """Build a professional table with consistent styling"""
        table = Table(data, colWidths=col_widths, repeatRows=1 if has_header else 0)
        
        style_commands = [
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_GREY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # Body
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TEXTCOLOR', (0, 1), (-1, -1), TEXT_COLOR),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_GREY]),
        ]
        
        if has_header:
            style_commands.extend([
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), BRAND_COLOR),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('LINEBELOW', (0, 0), (-1, 0), 2, BRAND_COLOR),
            ])
        
        table.setStyle(TableStyle(style_commands))
        return table

    def _parse_executive_summary(self, llm_insights: str) -> Dict[str, str]:
        """Parse LLM insights into structured sections"""
        sections = {
            'overview': '',
            'highlights': '',
            'regional': '',
            'products': '',
            'trends': '',
            'concerns': '',
            'recommendations': ''
        }
        
        # Current section tracker
        current_section = 'overview'
        
        # Split into lines (handling standard newlines)
        lines = llm_insights.replace('\\n', '\n').split('\n')
        
        for line in lines:
            line_clean = line.strip()
            line_upper = line_clean.upper()
            
            # Robust header detection (handles "1. OVERVIEW" or just "OVERVIEW")
            # We check if the line acts as a header (short & uppercase-ish)
            
            is_header = False
            if 'OVERVIEW' in line_upper and len(line_upper) < 30:
                current_section = 'overview'
                is_header = True
            elif ('HIGHLIGHT' in line_upper or 'KEY PERFORMANCE' in line_upper) and len(line_upper) < 40:
                current_section = 'highlights'
                is_header = True
            elif 'REGIONAL' in line_upper and len(line_upper) < 40:
                current_section = 'regional'
                is_header = True
            elif 'PRODUCT' in line_upper and len(line_upper) < 40:
                current_section = 'products'
                is_header = True
            elif ('TEMPORAL' in line_upper or 'TREND' in line_upper or 'TIME' in line_upper) and len(line_upper) < 40:
                current_section = 'trends'
                is_header = True
            elif ('CONCERN' in line_upper or 'CRITICAL' in line_upper or 'RISK' in line_upper) and len(line_upper) < 40:
                current_section = 'concerns'
                is_header = True
            elif ('RECOMMENDATION' in line_upper or 'ACTION' in line_upper) and len(line_upper) < 50:
                current_section = 'recommendations'
                is_header = True
            
            # Append content if it's not the header itself
            if not is_header and line_clean:
                sections[current_section] += line_clean + '\n'
        
        # Clean up sections
        for key in sections:
            sections[key] = sections[key].strip()
        
        return sections

    def _create_cover_page(self, report_type: str) -> List:
        """Create professional cover page"""
        story = []
        
        story.append(Spacer(1, 2 * inch))
        
        # Main title
        story.append(Paragraph(
            "SALES ANALYTICS REPORT",
            self.cover_title
        ))
        
        story.append(Spacer(1, 0.3 * inch))
        
        # Report details
        story.append(Paragraph(
            f"Reporting Period: {report_type.upper()}",
            self.cover_subtitle
        ))
        story.append(Paragraph(
            datetime.now().strftime('%B %d, %Y'),
            self.cover_subtitle
        ))
        
        story.append(Spacer(1, 2.5 * inch))
        
        # Company info box (FIXED SYNTAX)
        company_info = """
        <para alignment="center">
        <b><font size="12">VectorMind Analytics Platform</font></b><br/>
        <font size="10">Intelligent Sales Analysis &amp; Forecasting</font><br/>
        <i><font size="9">Powered by AI-Driven Insights</font></i>
        </para>
        """
        story.append(Paragraph(company_info, self.body_text))
        
        story.append(PageBreak())
        
        return story

    def _create_executive_summary_section(self, llm_insights: str) -> List:
        """Create well-formatted executive summary"""
        story = []
        
        story.append(Paragraph("EXECUTIVE SUMMARY", self.section_header))
        story.append(Spacer(1, 0.1 * inch))
        
        # Parse the insights into sections
        sections = self._parse_executive_summary(llm_insights)
        
        def format_text(text):
            if not text: return ""
            # Fix newlines first
            text = text.replace('\\n', '\n')
            
            # Strategy: Replace bullet-like markers with HTML breaks/bullets
            # 1. Handle actual newlines followed by dash/bullet
            text = re.sub(r'\n\s*[-•*]\s*', '<br/>&bull; ', text)
            
            # 2. Handle inline dashes that look like new bullets (e.g. ". - ")
            text = re.sub(r'\.\s+[-•*]\s+', '.<br/>&bull; ', text)
            
            # 3. Handle just newlines
            text = text.replace('\n', '<br/>')
            
            # 4. Handle initial bullet if text starts with one
            if text.startswith('- ') or text.startswith('• '):
                 text = '&bull; ' + text[2:]
                 
            return text
        
        # Overview
        if sections['overview']:
            story.append(Paragraph(
                format_text(sections['overview']),
                self.body_text
            ))
            story.append(Spacer(1, 0.15 * inch))
        
        # Key Highlights in box
        if sections['highlights']:
            story.append(Paragraph("KEY HIGHLIGHTS", self.subsection_header))
            story.append(Spacer(1, 0.1 * inch))
            story.append(Paragraph(
                format_text(sections['highlights']),
                self.highlight_box
            ))
        
        # Other sections as regular paragraphs
        for section_key, section_title in [
            ('regional', 'REGIONAL PERFORMANCE'),
            ('products', 'PRODUCT ANALYSIS'),
            ('trends', 'TEMPORAL TRENDS'),
            ('concerns', 'CRITICAL CONCERNS'),
            ('recommendations', 'STRATEGIC RECOMMENDATIONS')
        ]:
            if sections[section_key]:
                story.append(Paragraph(section_title, self.subsection_header))
                story.append(Paragraph(
                    format_text(sections[section_key]),
                    self.body_text
                ))
                story.append(Spacer(1, 0.1 * inch))
        
        return story

    def generate_report(self, 
                       analytics_data: Dict,
                       forecast_data: Dict,
                       llm_insights: str,
                       report_type: str = "weekly",
                       previous_period_data: Optional[Dict] = None) -> str:
        """
        Generate professional 3-4 page sales report
        
        Args:
            analytics_data: Current period analytics
            forecast_data: Forecast predictions
            llm_insights: AI-generated executive summary
            report_type: Report type (daily/weekly/monthly)
            previous_period_data: Previous period for trend comparison
            
        Returns:
            Path to generated PDF
        """
        
        # Sanitize inputs
        analytics_data = analytics_data or {}
        forecast_data = forecast_data or {}
        llm_insights = llm_insights or "No insights available."
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
        filepath = self.reports_dir / f"sales_report_{report_type}_{timestamp}.pdf"
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            topMargin=60,
            bottomMargin=60,
            leftMargin=60,
            rightMargin=60
        )
        
        # Set metadata
        doc.title = f"VectorMind Sales Report - {timestamp}"
        doc.author = "VectorMind AI Analytics"
        doc.subject = f"{report_type.capitalize()} Sales Analysis"
        
        story = []
        
        # ==================== PAGE 1: COVER ====================
        story.extend(self._create_cover_page(report_type))
        
        # ==================== EXECUTIVE SUMMARY ====================
        story.extend(self._create_executive_summary_section(llm_insights))
        
        story.append(Spacer(1, 0.15 * inch))
        
        # ==================== KPI TABLE ====================
        story.append(Paragraph("KEY PERFORMANCE INDICATORS", self.section_header))
        
        if 'kpis' in analytics_data:
            kpis = analytics_data['kpis']
            
            # Removed Trend/Status columns as requested to cleaner look
            kpi_data = [['METRIC', 'CURRENT VALUE']]
            
            metrics = [
                ('Total Revenue', 'total_revenue', self._format_currency),
                ('Total Units', 'total_units', lambda x: f"{x:,}"),
                ('Total Orders', 'total_orders', lambda x: f"{x:,}"),
                ('Avg Order Value', 'avg_order_value', lambda x: f"${x:.2f}"),
            ]
            
            for label, key, formatter in metrics:
                current = kpis.get(key, 0)
                kpi_data.append([
                    label,
                    formatter(current)
                ])
            
            table = self._build_professional_table(
                kpi_data,
                col_widths=[4.0*inch, 3.0*inch]
            )
            story.append(table)
        
        story.append(Spacer(1, 0.2 * inch))
        
        # ==================== REGIONAL PERFORMANCE ====================
        if 'regional' in analytics_data and analytics_data['regional']:
            story.append(Paragraph("REGIONAL PERFORMANCE", self.section_header))
            
            regional_data = [['RANK', 'REGION', 'REVENUE', 'UNITS', 'SHARE %']]
            
            for idx, region in enumerate(analytics_data['regional'].get('by_region', [])[:8], 1):
                regional_data.append([
                    str(idx),
                    region.get('region', 'N/A'),
                    self._format_currency(region.get('revenue', 0)),
                    f"{region.get('units', 0):,}",
                    f"{region.get('revenue_share', 0):.1f}%"
                ])
            
            table = self._build_professional_table(
                regional_data,
                col_widths=[0.6*inch, 2.5*inch, 1.5*inch, 1.2*inch, 1.2*inch]
            )
            story.append(table)
        
        story.append(Spacer(1, 0.2 * inch))
        
        # ==================== PRODUCTS & FORECAST ====================
        if 'products' in analytics_data and analytics_data['products']:
            story.append(Paragraph("TOP PRODUCTS", self.section_header))
            
            product_data = [['RANK', 'PRODUCT', 'REVENUE', 'UNITS', 'AVG PRICE']]
            
            for idx, product in enumerate(analytics_data['products'].get('by_product', [])[:12], 1):
                revenue = product.get('revenue', 0)
                units = product.get('units', 1)
                avg_price = revenue / units if units > 0 else 0
                
                product_data.append([
                    str(idx),
                    product.get('product', 'N/A')[:35],  # Truncate long names
                    self._format_currency(revenue),
                    f"{units:,}",
                    f"${avg_price:.2f}"
                ])
            
            table = self._build_professional_table(
                product_data,
                col_widths=[0.6*inch, 3.0*inch, 1.2*inch, 1.0*inch, 1.2*inch]
            )
            story.append(table)
        
        story.append(Spacer(1, 0.2 * inch))
        
        # ==================== FORECAST SECTION ====================
        story.append(Paragraph("SALES FORECAST", self.section_header))
        
        forecast_7 = forecast_data.get('7_day', [])
        forecast_30 = forecast_data.get('30_day', [])
        
        if forecast_7 or forecast_30:
            forecast_text = "<b>Forward-Looking Analysis</b><br/><br/>"
            
            if forecast_7:
                # FIX: use 'forecast' key instead of 'revenue'
                total_7 = sum(f.get('forecast', 0) for f in forecast_7)
                forecast_text += f"<b>7-Day Forecast:</b><br/>"
                forecast_text += f"• Predicted periods: {len(forecast_7)} days<br/>"
                forecast_text += f"• Total projected revenue: {self._format_currency(total_7)}<br/><br/>"
            
            if forecast_30:
                # FIX: use 'forecast' key instead of 'revenue'
                total_30 = sum(f.get('forecast', 0) for f in forecast_30)
                forecast_text += f"<b>30-Day Forecast:</b><br/>"
                forecast_text += f"• Predicted periods: {len(forecast_30)} days<br/>"
                forecast_text += f"• Total projected revenue: {self._format_currency(total_30)}<br/><br/>"
            
            forecast_text += "<i>These forecasts are generated using machine learning algorithms " \
                           "trained on historical sales patterns. Use 7-day forecasts for tactical " \
                           "planning and 30-day forecasts for strategic budgeting.</i>"
            
            story.append(Paragraph(forecast_text, self.body_text))
        else:
            story.append(Paragraph(
                "No forecast data available for this period.",
                self.body_text
            ))
        
        # ==================== BUILD PDF ====================
        doc.build(
            story,
            onFirstPage=self._add_header_footer,
            onLaterPages=self._add_header_footer
        )
        
        logger.info(f"✓ Professional report generated: {filepath}")
        return str(filepath)


# ==================== TESTING ====================
if __name__ == "__main__":
    
    agent = ReportAgent()
    
    # Mock data with proper structure
    mock_analytics = {
        'kpis': {
            'total_revenue': 785930000,
            'total_units': 116649,
            'total_orders': 128975,
            'avg_order_value': 609.36
        },
        'regional': {
            'by_region': [
                {'region': 'Maharashtra', 'revenue': 13340000, 'units': 15000, 'revenue_share': 16.97},
                {'region': 'Karnataka', 'revenue': 10480000, 'units': 12000, 'revenue_share': 13.33},
                {'region': 'Telangana', 'revenue': 6920000, 'units': 8000, 'revenue_share': 8.80},
            ]
        },
        'products': {
            'by_product': [
                {'product': 'J0230-SKD-M', 'revenue': 527699, 'units': 800},
                {'product': 'JNE3797-KR-L', 'revenue': 524581, 'units': 750},
                {'product': 'Product C', 'revenue': 320000, 'units': 500},
            ]
        }
    }
    
    # Mock Forecast uses 'forecast' keys (FIX)
    mock_forecast = {
        '7_day': [{'forecast': 5000000} for _ in range(7)],
        '30_day': [{'forecast': 4800000} for _ in range(30)]
    }
    
    # Mock Insights (Syntax Fix Applied)
    mock_insights = """
OVERVIEW

The company achieved total revenue of $785.93M with 116,649 units sold across 128,975 orders during the reporting period. However, a recent 10.68% month-over-month revenue decline requires immediate strategic attention.

KEY HIGHLIGHTS

- Total Revenue: $785.93M (+10.7% vs previous period)
- Total Units Sold: 116,649 (+6.0% vs previous period)
- Average Order Value: $609.36 (+3.3% vs previous period)
- Month-over-Month Decline: -10.68% (critical concern)

REGIONAL PERFORMANCE

Maharashtra leads regional performance with $13.34M (16.97% market share), followed by Karnataka at $10.48M and Telangana at $6.92M. These three regions collectively represent 39% of total revenue, demonstrating strong geographic concentration.

PRODUCT ANALYSIS

The product portfolio shows concentrated performance at the top. Leading products include J0230-SKD-M ($527.7K) and JNE3797-KR-L ($524.6K), which demonstrate strong market demand.

TEMPORAL TRENDS

Weekly revenue analysis reveals volatility, with peak performance in Week 18 ($7.19M) followed by a significant decline to $1.90M in Week 26. This represents a 73.6% drop from peak.

CRITICAL CONCERNS

The 10.68% month-over-month revenue decline is the primary concern requiring immediate intervention. Combined with the 73.6% drop from weekly peak performance, this trend suggests seasonal headwinds or execution challenges.

STRATEGIC RECOMMENDATIONS

1. Conduct root cause analysis of the revenue decline examining customer behavior and competitive dynamics from Weeks 18-26
2. Develop targeted growth initiatives for underperforming regions to diversify revenue sources
3. Analyze the performance gap between top products and long tail to identify quick wins
4. Investigate whether decline stems from reduced order frequency or lost customers
5. Ensure stock levels for top-performing products are optimized to prevent stockouts
    """
    
    try:
        report_path = agent.generate_report(
            analytics_data=mock_analytics,
            forecast_data=mock_forecast,
            llm_insights=mock_insights,
            report_type="weekly"
        )
        print(f"✓ Report generated successfully: {report_path}")
    except Exception as e:
        print(f"Error: {e}")
