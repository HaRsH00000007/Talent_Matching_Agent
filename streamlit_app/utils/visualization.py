import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Any
import pandas as pd

class Visualizer:
    """Create visualizations for match results"""
    
    @staticmethod
    def create_match_score_chart(matches: List[Dict[str, Any]]) -> go.Figure:
        """
        Create horizontal bar chart of match scores
        
        Args:
            matches: List of match dictionaries
            
        Returns:
            Plotly figure
        """
        if not matches:
            return None
        
        names = [m["candidate"].get("name", f"Candidate {i+1}") 
                for i, m in enumerate(matches)]
        scores = [m["match_score"] * 100 for m in matches]
        
        fig = go.Figure(data=[
            go.Bar(
                x=scores,
                y=names,
                orientation='h',
                marker=dict(
                    color=scores,
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Score %")
                ),
                text=[f"{s:.1f}%" for s in scores],
                textposition='auto'
            )
        ])
        
        fig.update_layout(
            title="Candidate Match Scores",
            xaxis_title="Match Score (%)",
            yaxis_title="Candidates",
            height=max(300, len(matches) * 50),
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_score_breakdown(match: Dict[str, Any]) -> go.Figure:
        """
        Create radar chart showing score breakdown
        
        Args:
            match: Single match dictionary
            
        Returns:
            Plotly figure
        """
        categories = ['Semantic Match', 'Rating', 'Experience']
        values = [
            match.get("semantic_score", 0) * 100,
            match.get("rating_score", 0) * 100,
            match.get("experience_score", 0) * 100
        ]
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='Scores'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )
            ),
            showlegend=False,
            title=f"Score Breakdown: {match['candidate'].get('name', 'Candidate')}"
        )
        
        return fig
    
    @staticmethod
    def create_availability_pie(matches: List[Dict[str, Any]]) -> go.Figure:
        """
        Create pie chart of candidate availability
        
        Args:
            matches: List of matches
            
        Returns:
            Plotly figure
        """
        if not matches:
            return None
        
        availability_counts = {}
        for match in matches:
            avail = match.get("availability", "unknown")
            availability_counts[avail] = availability_counts.get(avail, 0) + 1
        
        fig = go.Figure(data=[go.Pie(
            labels=list(availability_counts.keys()),
            values=list(availability_counts.values()),
            hole=0.3
        )])
        
        fig.update_layout(
            title="Candidate Availability",
            showlegend=True
        )
        
        return fig
    
    @staticmethod
    def create_experience_distribution(matches: List[Dict[str, Any]]) -> go.Figure:
        """
        Create histogram of experience years
        
        Args:
            matches: List of matches
            
        Returns:
            Plotly figure
        """
        if not matches:
            return None
        
        experience_years = [
            m["candidate"].get("experience_years", 0) 
            for m in matches
        ]
        
        fig = go.Figure(data=[go.Histogram(
            x=experience_years,
            nbinsx=10,
            marker_color='indianred'
        )])
        
        fig.update_layout(
            title="Experience Distribution",
            xaxis_title="Years of Experience",
            yaxis_title="Number of Candidates",
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_skills_wordcloud_data(matches: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Prepare skills frequency data for word cloud
        
        Args:
            matches: List of matches
            
        Returns:
            Dictionary of skill -> frequency
        """
        skills_count = {}
        
        for match in matches:
            skills = match["candidate"].get("skills", [])
            for skill in skills:
                skill_lower = skill.lower()
                skills_count[skill_lower] = skills_count.get(skill_lower, 0) + 1
        
        return skills_count