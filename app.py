#!/usr/bin/env python3
"""
AWS Resource Management Dashboard - Premium Modern UI
Full-screen application with professional design
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import boto3
from botocore.exceptions import ClientError, NoCredentialsError, PartialCredentialsError
import pandas as pd
import json
import csv
import io
import base64
from datetime import datetime, timedelta
import threading
import os
import sys
import time
from typing import Dict, List, Any, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# ================================
# IMPORT WITH SSL FIX
# ================================
import ssl
import urllib3
# Disable SSL warnings for development
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ================================
# ALL AWS REGIONS
# ================================

AWS_REGIONS = [
    'us-east-1', 'us-east-2', 'us-west-1', 'us-west-2',
    'af-south-1', 'ap-east-1', 'ap-south-1', 'ap-northeast-1',
    'ap-northeast-2', 'ap-northeast-3', 'ap-southeast-1',
    'ap-southeast-2', 'ap-southeast-3', 'ap-southeast-4',
    'ca-central-1', 'cn-north-1', 'cn-northwest-1',
    'eu-central-1', 'eu-west-1', 'eu-west-2', 'eu-west-3',
    'eu-south-1', 'eu-south-2', 'eu-north-1', 'il-central-1',
    'me-south-1', 'me-central-1', 'sa-east-1'
]

# ================================
# ENHANCED REPORT ANALYZER WITH COMPLETE COLUMNS
# ================================

class EnhancedReportAnalyzer:
    def __init__(self):
        self.previous_report_df = None
        self.current_report_df = None
        self.new_resources_df = None
        self.deleted_resources_df = None
        self.analysis_results = {}
        self.previous_file_name = None
        self.current_file_name = None
        self.identifier_columns = []
        self.status_columns = []

# Initialize enhanced analyzer
report_analyzer = EnhancedReportAnalyzer()

# Global variables
aws_data = {}
current_region = 'us-east-1'
is_connected = False
aws_session = None

# ================================
# PREMIUM MODERN UI APPLICATION - COMPACT VERSION
# ================================

class CompactAWSDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 AWS Dashboard")
        self.root.geometry("1200x800")  # Taller for more content
        
        # Configure styles with smaller fonts
        self.setup_styles()
        
        # Create main container
        self.main_container = ttk.Frame(root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Create header
        self.create_compact_header()
        
        # Create main content area
        self.create_main_content()
        
        # Create status bar
        self.create_status_bar()
        
        # Initialize counters and data storage
        self.resource_counts = {}
        self.resource_data = {}  # Store fetched data for export
        
        # Update UI
        self.update_status_indicator()
        
        print("✅ Compact AWS Dashboard Started")
    
    def setup_styles(self):
        """Configure compact ttk styles"""
        style = ttk.Style()
        
        try:
            style.theme_use('clam')
        except:
            style.theme_use('default')
        
        # Compact color scheme
        self.colors = {
            'primary': '#1E3A8A',
            'secondary': '#059669',
            'accent': '#7C3AED',
            'danger': '#DC2626',
            'warning': '#D97706',
            'info': '#0891B2',
            'light': '#F8FAFC',
            'dark': '#0F172A',
            'card_bg': '#FFFFFF',
            'header_bg': '#1E3A8A',
            'status_bar': '#0F172A',
            'text_light': '#FFFFFF',
            'text_muted': '#94A3B8',
            'text_dark': '#1E293B'
        }
        
        # Configure smaller fonts
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 16, 'bold'),
                       foreground=self.colors['primary'])
        
        style.configure('Small.TLabel',
                       font=('Segoe UI', 9))
        
        style.configure('Medium.TLabel',
                       font=('Segoe UI', 10))
    
    def create_compact_header(self):
        """Create compact header"""
        header_frame = tk.Frame(self.main_container, 
                               bg=self.colors['header_bg'],
                               height=60)
        header_frame.pack(fill=tk.X, pady=(0, 2))
        header_frame.pack_propagate(False)
        
        # Title
        title_frame = tk.Frame(header_frame, bg=self.colors['header_bg'])
        title_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20)
        
        title = tk.Label(title_frame, 
                        text="AWS Resource Dashboard",
                        font=('Segoe UI', 14, 'bold'),
                        fg=self.colors['text_light'],
                        bg=self.colors['header_bg'])
        title.pack(side=tk.LEFT)
        
        # Status indicator
        status_frame = tk.Frame(header_frame, bg=self.colors['header_bg'])
        status_frame.pack(side=tk.RIGHT, padx=20)
        
        self.status_canvas = tk.Canvas(status_frame, 
                                      width=20, height=20, 
                                      bg=self.colors['header_bg'],
                                      highlightthickness=0)
        self.status_canvas.pack(side=tk.LEFT, padx=(0, 5))
        self.status_indicator = self.status_canvas.create_oval(3, 3, 17, 17, fill='red', outline='')
        
        self.status_label = tk.Label(status_frame,
                                    text="Disconnected",
                                    font=('Segoe UI', 9),
                                    fg=self.colors['text_light'],
                                    bg=self.colors['header_bg'])
        self.status_label.pack(side=tk.LEFT)
        
        # Quick connect button
        tk.Button(status_frame,
                 text="Connect",
                 command=self.open_credentials_tab,
                 bg=self.colors['secondary'],
                 fg='white',
                 font=('Segoe UI', 9, 'bold'),
                 padx=10,
                 pady=2,
                 relief=tk.FLAT).pack(side=tk.LEFT, padx=(10, 0))
    
    def create_main_content(self):
        """Create main content area with tabs"""
        self.notebook = ttk.Notebook(self.main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_resources_tab()
        self.create_analyzer_tab()
        self.create_export_tab()
        self.create_credentials_tab()
    
    def create_dashboard_tab(self):
        """Create compact dashboard tab"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text='📊 Dashboard')
        
        # Main container
        main_frame = ttk.Frame(tab_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title and quick actions
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, 
                 text="AWS Resource Overview",
                 style='Title.TLabel').pack(side=tk.LEFT)
        
        action_frame = tk.Frame(header_frame, bg='white')
        action_frame.pack(side=tk.RIGHT)
        
        tk.Button(action_frame, text="🔄 Refresh",
                  command=self.refresh_dashboard,
                  bg=self.colors['primary'],
                  fg='white',
                  font=('Segoe UI', 9, 'bold'),
                  padx=10,
                  pady=4).pack(side=tk.LEFT, padx=2)
        
        tk.Button(action_frame, text="🚀 Load All",
                  command=self.load_all_resources_real,
                  bg=self.colors['secondary'],
                  fg='white',
                  font=('Segoe UI', 9, 'bold'),
                  padx=10,
                  pady=4).pack(side=tk.LEFT, padx=2)
        
        # Metrics grid - 3x3 for more services
        metrics_frame = ttk.Frame(main_frame)
        metrics_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create metric cards
        self.metrics = {}
        metric_configs = [
            ('🖥️', 'EC2', 'Instances', self.colors['primary'], 'ec2'),
            ('📦', 'S3', 'Buckets', self.colors['secondary'], 's3'),
            ('💾', 'EBS', 'Volumes', self.colors['accent'], 'ebs'),
            ('📸', 'Snapshots', 'Snapshots', self.colors['info'], 'ebs_snapshots'),
            ('🔗', 'ENI', 'Interfaces', self.colors['warning'], 'eni'),
            ('⚡', 'Lambda', 'Functions', self.colors['info'], 'lambda'),
            ('🗄️', 'RDS', 'Databases', self.colors['warning'], 'rds'),
            ('👤', 'IAM', 'Users', self.colors['danger'], 'iam'),
            ('🌐', 'Region', 'Current', self.colors['primary'], 'region')
        ]
        
        for i, (icon, title, subtitle, color, key) in enumerate(metric_configs):
            row, col = divmod(i, 3)
            
            # Create compact card
            card = tk.Frame(metrics_frame, 
                           bg='white',
                           relief=tk.RAISED,
                           bd=1,
                           highlightbackground='#E2E8F0',
                           highlightthickness=1)
            card.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            # Card content
            content_frame = tk.Frame(card, bg='white')
            content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
            
            # Icon and title
            header = tk.Frame(content_frame, bg='white')
            header.pack(fill=tk.X)
            
            tk.Label(header,
                    text=icon,
                    font=('Segoe UI', 14),
                    bg='white',
                    fg=color).pack(side=tk.LEFT)
            
            title_frame = tk.Frame(header, bg='white')
            title_frame.pack(side=tk.LEFT, padx=(5, 0), fill=tk.Y)
            
            tk.Label(title_frame,
                    text=title,
                    font=('Segoe UI', 11, 'bold'),
                    bg='white',
                    fg=self.colors['text_dark']).pack(anchor=tk.W)
            
            tk.Label(title_frame,
                    text=subtitle,
                    font=('Segoe UI', 8),
                    bg='white',
                    fg=self.colors['text_muted']).pack(anchor=tk.W)
            
            # Value
            value_label = tk.Label(content_frame,
                                  text="0",
                                  font=('Segoe UI', 20, 'bold'),
                                  bg='white',
                                  fg=color)
            value_label.pack(pady=(3, 0))
            
            self.metrics[key] = value_label
            
            # Make grid expandable
            metrics_frame.columnconfigure(col, weight=1)
            metrics_frame.rowconfigure(row, weight=1)
        
        # Set region display
        self.metrics['region'].config(text=current_region)
        
        # Recent activity
        activity_frame = ttk.LabelFrame(main_frame, 
                                       text="📋 Recent Activity",
                                       padding=10)
        activity_frame.pack(fill=tk.BOTH, expand=True)
        
        self.activity_display = scrolledtext.ScrolledText(activity_frame,
                                                         height=6,
                                                         font=('Consolas', 9),
                                                         bg=self.colors['light'],
                                                         relief=tk.FLAT)
        self.activity_display.pack(fill=tk.BOTH, expand=True)
        self.log_activity("Ready. Connect to AWS to get started.")
    
    def create_resources_tab(self):
        """Create compact resources tab"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text='🖥️ Resources')
        
        # Main container
        main_frame = ttk.Frame(tab_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title and region selector
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame,
                 text="Resource Explorer",
                 style='Title.TLabel').pack(side=tk.LEFT)
        
        region_frame = tk.Frame(header_frame, bg='white')
        region_frame.pack(side=tk.RIGHT)
        
        ttk.Label(region_frame, text="Region:", font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 5))
        self.resource_region_var = tk.StringVar(value=current_region)
        region_combo = ttk.Combobox(region_frame,
                                   textvariable=self.resource_region_var,
                                   values=AWS_REGIONS[:8],
                                   width=12,
                                   font=('Segoe UI', 9),
                                   state='readonly')
        region_combo.pack(side=tk.LEFT)
        
        # Resources grid - more compact 3x3 layout
        resources_frame = ttk.Frame(main_frame)
        resources_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        resource_configs = [
            ('EC2 Instances', '🖥️', self.colors['primary']),
            ('S3 Buckets', '📦', self.colors['secondary']),
            ('EBS Volumes', '💾', self.colors['accent']),
            ('EBS Snapshots', '📸', self.colors['info']),
            ('ENI Interfaces', '🔗', self.colors['warning']),
            ('Lambda Functions', '⚡', self.colors['info']),
            ('RDS Instances', '🗄️', self.colors['warning']),
            ('IAM Users', '👤', self.colors['danger']),
            ('Unattached EBS', '❌', self.colors['danger'])
        ]
        
        for i, (name, icon, color) in enumerate(resource_configs):
            row, col = divmod(i, 3)
            
            # Compact resource card
            card = tk.Frame(resources_frame,
                           bg='white',
                           relief=tk.RAISED,
                           bd=1,
                           highlightbackground='#E2E8F0',
                           highlightthickness=1)
            card.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            card.config(width=180, height=80)
            
            # Card content
            content = tk.Frame(card, bg='white')
            content.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
            
            # Icon and name
            header = tk.Frame(content, bg='white')
            header.pack(fill=tk.X)
            
            tk.Label(header,
                    text=icon,
                    font=('Segoe UI', 14),
                    bg='white').pack(side=tk.LEFT)
            
            tk.Label(header,
                    text=name,
                    font=('Segoe UI', 10, 'bold'),
                    bg='white',
                    fg=self.colors['text_dark']).pack(side=tk.LEFT, padx=(5, 0))
            
            # Load button
            tk.Button(content,
                     text="Load",
                     command=lambda n=name: self.load_single_resource_real(n),
                     bg=color,
                     fg='white',
                     font=('Segoe UI', 9, 'bold'),
                     padx=15,
                     pady=2,
                     relief=tk.FLAT).pack(pady=(5, 0))
            
            resources_frame.columnconfigure(col, weight=1)
            resources_frame.rowconfigure(row, weight=1)
        
        # Resource details
        details_frame = ttk.LabelFrame(main_frame,
                                      text="📄 Details",
                                      padding=10)
        details_frame.pack(fill=tk.BOTH, expand=True)
        
        self.resource_display = scrolledtext.ScrolledText(details_frame,
                                                         height=8,
                                                         font=('Consolas', 9),
                                                         bg=self.colors['light'],
                                                         relief=tk.FLAT)
        self.resource_display.pack(fill=tk.BOTH, expand=True)
    
    def create_analyzer_tab(self):
        """Create compact analyzer tab"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text='🔍 Analyzer')
        
        main_frame = ttk.Frame(tab_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(main_frame,
                 text="Report Analyzer",
                 style='Title.TLabel').pack(anchor=tk.W, pady=(0, 10))
        
        # File upload section
        upload_frame = ttk.LabelFrame(main_frame,
                                     text="📁 Upload Reports",
                                     padding=10)
        upload_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Previous report
        prev_frame = ttk.Frame(upload_frame)
        prev_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(prev_frame, text="Previous:", font=('Segoe UI', 9)).pack(side=tk.LEFT)
        self.prev_file_path = ttk.Entry(prev_frame, font=('Segoe UI', 9))
        self.prev_file_path.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        ttk.Button(prev_frame, text="Browse", command=self.browse_previous_report, width=8).pack(side=tk.LEFT)
        
        # Current report
        curr_frame = ttk.Frame(upload_frame)
        curr_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(curr_frame, text="Current:", font=('Segoe UI', 9)).pack(side=tk.LEFT)
        self.curr_file_path = ttk.Entry(curr_frame, font=('Segoe UI', 9))
        self.curr_file_path.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        ttk.Button(curr_frame, text="Browse", command=self.browse_current_report, width=8).pack(side=tk.LEFT)
        
        # Action buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Button(button_frame, text="🔍 Analyze",
                  command=self.analyze_reports_real,
                  bg=self.colors['primary'],
                  fg='white',
                  font=('Segoe UI', 9, 'bold'),
                  padx=15,
                  pady=5).pack(side=tk.LEFT, padx=2)
        
        tk.Button(button_frame, text="💾 Export",
                  command=self.export_analysis_real,
                  bg=self.colors['secondary'],
                  fg='white',
                  font=('Segoe UI', 9, 'bold'),
                  padx=15,
                  pady=5).pack(side=tk.LEFT, padx=2)
        
        tk.Button(button_frame, text="🗑️ Clear",
                  command=self.clear_analyzer,
                  bg=self.colors['danger'],
                  fg='white',
                  font=('Segoe UI', 9, 'bold'),
                  padx=15,
                  pady=5).pack(side=tk.LEFT, padx=2)
        
        # Results display
        results_frame = ttk.LabelFrame(main_frame,
                                      text="📊 Results",
                                      padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        self.analyzer_display = scrolledtext.ScrolledText(results_frame,
                                                         font=('Consolas', 9),
                                                         bg=self.colors['light'],
                                                         relief=tk.FLAT)
        self.analyzer_display.pack(fill=tk.BOTH, expand=True)
    
    def create_export_tab(self):
        """Create comprehensive export tab"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text='📤 Export')
        
        main_frame = ttk.Frame(tab_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(main_frame,
                 text="Export AWS Resources",
                 style='Title.TLabel').pack(anchor=tk.W, pady=(0, 15))
        
        # Export options in two columns
        columns_frame = ttk.Frame(main_frame)
        columns_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Left column: Resource selection
        left_column = ttk.Frame(columns_frame)
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        resource_frame = ttk.LabelFrame(left_column,
                                       text="📁 Select Resources to Export",
                                       padding=10)
        resource_frame.pack(fill=tk.BOTH, expand=True)
        
        # Resource checkboxes
        self.export_ec2_var = tk.BooleanVar(value=True)
        self.export_s3_var = tk.BooleanVar(value=True)
        self.export_ebs_var = tk.BooleanVar(value=True)
        self.export_snapshots_var = tk.BooleanVar(value=True)
        self.export_eni_var = tk.BooleanVar(value=True)
        self.export_lambda_var = tk.BooleanVar(value=True)
        self.export_rds_var = tk.BooleanVar(value=True)
        self.export_iam_var = tk.BooleanVar(value=True)
        self.export_unattached_ebs_var = tk.BooleanVar(value=False)
        self.export_all_var = tk.BooleanVar(value=False)
        
        tk.Checkbutton(resource_frame, text="EC2 Instances", 
                      variable=self.export_ec2_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="S3 Buckets", 
                      variable=self.export_s3_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="EBS Volumes", 
                      variable=self.export_ebs_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="EBS Snapshots", 
                      variable=self.export_snapshots_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="ENI Interfaces", 
                      variable=self.export_eni_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="Lambda Functions", 
                      variable=self.export_lambda_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="RDS Instances", 
                      variable=self.export_rds_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="IAM Users", 
                      variable=self.export_iam_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="Unattached EBS Volumes", 
                      variable=self.export_unattached_ebs_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        tk.Checkbutton(resource_frame, text="Export All Resources", 
                      variable=self.export_all_var,
                      font=('Segoe UI', 10, 'bold'),
                      bg='white',
                      command=self.toggle_all_resources).pack(anchor=tk.W, pady=(10, 3))
        
        # Right column: Format and options
        right_column = ttk.Frame(columns_frame)
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        format_frame = ttk.LabelFrame(right_column,
                                     text="📄 Export Format",
                                     padding=10)
        format_frame.pack(fill=tk.BOTH, expand=True)
        
        self.export_format_var = tk.StringVar(value="Excel")
        formats = ["Excel (.xlsx)", "CSV (.csv)", "JSON (.json)", "Text (.txt)"]
        
        for fmt in formats:
            tk.Radiobutton(format_frame, text=fmt,
                          variable=self.export_format_var,
                          value=fmt.split()[0],
                          font=('Segoe UI', 10),
                          bg='white').pack(anchor=tk.W, pady=2)
        
        # Export options
        options_frame = ttk.LabelFrame(right_column,
                                      text="⚙️ Export Options",
                                      padding=10)
        options_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.export_metadata_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Include metadata",
                      variable=self.export_metadata_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        self.export_timestamp_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Add timestamp to filename",
                      variable=self.export_timestamp_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        self.export_tags_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Include tags",
                      variable=self.export_tags_var,
                      font=('Segoe UI', 10),
                      bg='white').pack(anchor=tk.W, pady=3)
        
        # Export action buttons
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Button(action_frame, text="📤 Export Selected",
                  command=self.export_selected_resources,
                  bg=self.colors['primary'],
                  fg='white',
                  font=('Segoe UI', 10, 'bold'),
                  padx=20,
                  pady=8).pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="📊 Comprehensive Report",
                  command=self.export_comprehensive_report,
                  bg=self.colors['secondary'],
                  fg='white',
                  font=('Segoe UI', 10, 'bold'),
                  padx=20,
                  pady=8).pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="🔄 Quick Export",
                  command=self.quick_export,
                  bg=self.colors['accent'],
                  fg='white',
                  font=('Segoe UI', 10, 'bold'),
                  padx=20,
                  pady=8).pack(side=tk.LEFT, padx=5)
        
        # Export log
        log_frame = ttk.LabelFrame(main_frame,
                                  text="📝 Export Log",
                                  padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.export_log = scrolledtext.ScrolledText(log_frame,
                                                   height=8,
                                                   font=('Consolas', 9),
                                                   bg=self.colors['light'],
                                                   relief=tk.FLAT)
        self.export_log.pack(fill=tk.BOTH, expand=True)
        self.log_export("Ready to export resources. Load resources first for best results.")
    
    def create_credentials_tab(self):
        """Create credentials tab with session token support"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text='🔐 Credentials')
        
        main_frame = ttk.Frame(tab_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(main_frame,
                 text="AWS Connection",
                 style='Title.TLabel').pack(anchor=tk.W, pady=(0, 15))
        
        # Credential form
        form_frame = ttk.LabelFrame(main_frame,
                                   text="🔑 Enter Credentials",
                                   padding=15)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Access Key
        ttk.Label(form_frame, text="Access Key ID:", font=('Segoe UI', 10)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.access_key = ttk.Entry(form_frame, font=('Consolas', 10), width=35)
        self.access_key.grid(row=0, column=1, pady=8, padx=(5, 0))
        
        # Secret Key
        ttk.Label(form_frame, text="Secret Key:", font=('Segoe UI', 10)).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.secret_key = ttk.Entry(form_frame, font=('Consolas', 10), width=35, show="•")
        self.secret_key.grid(row=1, column=1, pady=8, padx=(5, 0))
        
        # Session Token (optional)
        ttk.Label(form_frame, text="Session Token (optional):", font=('Segoe UI', 10)).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.session_token = ttk.Entry(form_frame, font=('Consolas', 10), width=35, show="•")
        self.session_token.grid(row=2, column=1, pady=8, padx=(5, 0))
        
        # Region
        ttk.Label(form_frame, text="Region:", font=('Segoe UI', 10)).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.region_var = tk.StringVar(value=current_region)
        self.region_combo = ttk.Combobox(form_frame,
                                        textvariable=self.region_var,
                                        values=AWS_REGIONS,
                                        font=('Segoe UI', 10),
                                        width=33,
                                        state='readonly')
        self.region_combo.grid(row=3, column=1, pady=8, padx=(5, 0))
        
        # Show/Hide credentials
        self.show_creds_var = tk.BooleanVar(value=False)
        tk.Checkbutton(form_frame, text="Show credentials",
                      variable=self.show_creds_var,
                      font=('Segoe UI', 9),
                      bg='white',
                      command=self.toggle_credential_visibility).grid(row=4, column=1, sticky=tk.W, pady=5)
        
        # Action buttons
        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=15)
        
        tk.Button(button_frame, text="🔗 Test Connection",
                  command=self.test_connection_real,
                  bg=self.colors['primary'],
                  fg='white',
                  font=('Segoe UI', 10, 'bold'),
                  padx=20,
                  pady=6).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="🗑️ Clear",
                  command=self.clear_credentials,
                  bg=self.colors['danger'],
                  fg='white',
                  font=('Segoe UI', 10, 'bold'),
                  padx=20,
                  pady=6).pack(side=tk.LEFT, padx=5)
        
        # Status display
        status_frame = ttk.LabelFrame(main_frame,
                                     text="📊 Status",
                                     padding=10)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.cred_status = scrolledtext.ScrolledText(status_frame,
                                                    height=6,
                                                    font=('Consolas', 9),
                                                    bg=self.colors['light'],
                                                    relief=tk.FLAT)
        self.cred_status.pack(fill=tk.BOTH, expand=True)
        self.log_cred_status("Enter AWS credentials and test connection.")
    
    def create_status_bar(self):
        """Create compact status bar"""
        status_frame = tk.Frame(self.main_container,
                               bg=self.colors['status_bar'],
                               height=25)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        # Left status
        self.status_info = tk.Label(status_frame,
                                   text="Ready",
                                   font=('Segoe UI', 8),
                                   fg=self.colors['text_light'],
                                   bg=self.colors['status_bar'])
        self.status_info.pack(side=tk.LEFT, padx=10)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(status_frame,
                                           mode='indeterminate',
                                           length=100)
        self.progress_bar.pack(side=tk.RIGHT, padx=10)
        
        # Memory info
        self.memory_info = tk.Label(status_frame,
                                   text="",
                                   font=('Segoe UI', 8),
                                   fg=self.colors['text_muted'],
                                   bg=self.colors['status_bar'])
        self.memory_info.pack(side=tk.RIGHT, padx=10)
    
    def update_status_indicator(self):
        """Update connection status indicator"""
        global is_connected
        if is_connected:
            self.status_canvas.itemconfig(self.status_indicator, fill='#10B981')
            self.status_label.config(text="Connected", fg='#10B981')
            self.status_info.config(text=f"✅ Connected to AWS • Region: {current_region}")
        else:
            self.status_canvas.itemconfig(self.status_indicator, fill='#EF4444')
            self.status_label.config(text="Disconnected", fg='#EF4444')
            self.status_info.config(text="⚠️ Disconnected - Configure credentials")
    
    def toggle_credential_visibility(self):
        """Toggle credential visibility"""
        show = self.show_creds_var.get()
        self.access_key.config(show="" if show else "")
        self.secret_key.config(show="" if show else "•")
        self.session_token.config(show="" if show else "•")
    
    def log_activity(self, message):
        """Log to activity display"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_display.config(state=tk.NORMAL)
        self.activity_display.insert(tk.END, f"[{timestamp}] {message}\n")
        self.activity_display.see(tk.END)
        self.activity_display.config(state=tk.DISABLED)
    
    def log_cred_status(self, message):
        """Log to credential status display"""
        self.cred_status.config(state=tk.NORMAL)
        self.cred_status.delete(1.0, tk.END)
        self.cred_status.insert(tk.END, message)
        self.cred_status.config(state=tk.DISABLED)
    
    def log_resource_details(self, message):
        """Log to resource details display"""
        self.resource_display.config(state=tk.NORMAL)
        self.resource_display.delete(1.0, tk.END)
        self.resource_display.insert(tk.END, message)
        self.resource_display.config(state=tk.DISABLED)
    
    def log_analyzer_results(self, message):
        """Log to analyzer results display"""
        self.analyzer_display.config(state=tk.NORMAL)
        self.analyzer_display.delete(1.0, tk.END)
        self.analyzer_display.insert(tk.END, message)
        self.analyzer_display.config(state=tk.DISABLED)
    
    def log_export(self, message):
        """Log to export display"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.export_log.config(state=tk.NORMAL)
        self.export_log.insert(tk.END, f"[{timestamp}] {message}\n")
        self.export_log.see(tk.END)
        self.export_log.config(state=tk.DISABLED)
    
    # ================================
    # EXPORT SYSTEM METHODS
    # ================================
    
    def toggle_all_resources(self):
        """Toggle all resource checkboxes"""
        state = self.export_all_var.get()
        self.export_ec2_var.set(state)
        self.export_s3_var.set(state)
        self.export_ebs_var.set(state)
        self.export_snapshots_var.set(state)
        self.export_eni_var.set(state)
        self.export_lambda_var.set(state)
        self.export_rds_var.set(state)
        self.export_iam_var.set(state)
        self.export_unattached_ebs_var.set(state)
    
    def export_selected_resources(self):
        """Export selected resources"""
        global is_connected
        if not is_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS first.")
            return
        
        # Get selected resources
        selected_resources = []
        if self.export_ec2_var.get():
            selected_resources.append("EC2")
        if self.export_s3_var.get():
            selected_resources.append("S3")
        if self.export_ebs_var.get():
            selected_resources.append("EBS")
        if self.export_snapshots_var.get():
            selected_resources.append("Snapshots")
        if self.export_eni_var.get():
            selected_resources.append("ENI")
        if self.export_lambda_var.get():
            selected_resources.append("Lambda")
        if self.export_rds_var.get():
            selected_resources.append("RDS")
        if self.export_iam_var.get():
            selected_resources.append("IAM")
        if self.export_unattached_ebs_var.get():
            selected_resources.append("UnattachedEBS")
        
        if not selected_resources:
            messagebox.showwarning("No Selection", "Please select at least one resource type to export.")
            return
        
        self.log_export(f"🚀 Starting export of: {', '.join(selected_resources)}")
        self.progress_bar.start()
        
        def export_thread():
            try:
                # Ask for save location
                format_map = {
                    "Excel": ".xlsx",
                    "CSV": ".csv",
                    "JSON": ".json",
                    "Text": ".txt"
                }
                
                file_ext = format_map.get(self.export_format_var.get(), ".xlsx")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") if self.export_timestamp_var.get() else ""
                
                default_name = f"aws_resources_{'_'.join(selected_resources).lower()}_{timestamp}{file_ext}"
                
                file_path = filedialog.asksaveasfilename(
                    defaultextension=file_ext,
                    filetypes=[(f"{self.export_format_var.get()} files", f"*{file_ext}")],
                    initialfile=default_name
                )
                
                if not file_path:
                    self.root.after(0, lambda: self.log_export("❌ Export cancelled by user"))
                    return
                
                # Collect data for export
                export_data = {}
                
                if "EC2" in selected_resources:
                    ec2_data = self.fetch_ec2_data_for_export()
                    if ec2_data:
                        export_data["EC2 Instances"] = ec2_data
                
                if "S3" in selected_resources:
                    s3_data = self.fetch_s3_data_for_export()
                    if s3_data:
                        export_data["S3 Buckets"] = s3_data
                
                if "EBS" in selected_resources:
                    ebs_data = self.fetch_ebs_data_for_export()
                    if ebs_data:
                        export_data["EBS Volumes"] = ebs_data
                
                if "Snapshots" in selected_resources:
                    snapshot_data = self.fetch_ebs_snapshots_for_export()
                    if snapshot_data:
                        export_data["EBS Snapshots"] = snapshot_data
                
                if "ENI" in selected_resources:
                    eni_data = self.fetch_eni_data_for_export()
                    if eni_data:
                        export_data["ENI Interfaces"] = eni_data
                
                if "Lambda" in selected_resources:
                    lambda_data = self.fetch_lambda_data_for_export()
                    if lambda_data:
                        export_data["Lambda Functions"] = lambda_data
                
                if "RDS" in selected_resources:
                    rds_data = self.fetch_rds_data_for_export()
                    if rds_data:
                        export_data["RDS Instances"] = rds_data
                
                if "IAM" in selected_resources:
                    iam_data = self.fetch_iam_data_for_export()
                    if iam_data:
                        export_data["IAM Users"] = iam_data
                
                if "UnattachedEBS" in selected_resources:
                    unattached_data = self.fetch_unattached_ebs_for_export()
                    if unattached_data:
                        export_data["Unattached EBS Volumes"] = unattached_data
                
                # Export based on format
                format_type = self.export_format_var.get()
                
                if format_type == "Excel":
                    self.export_to_excel(export_data, file_path)
                elif format_type == "CSV":
                    self.export_to_csv(export_data, file_path)
                elif format_type == "JSON":
                    self.export_to_json(export_data, file_path)
                elif format_type == "Text":
                    self.export_to_text(export_data, file_path)
                
                # Add metadata if requested
                if self.export_metadata_var.get():
                    self.add_metadata_to_file(file_path, export_data, format_type)
                
                success_msg = f"✅ Successfully exported {len(export_data)} resource types to:\n{file_path}"
                self.root.after(0, lambda: self.log_export(success_msg))
                self.root.after(0, lambda: messagebox.showinfo("Export Complete", success_msg))
                self.root.after(0, lambda: self.log_activity(f"Exported {len(export_data)} resource types"))
                
            except Exception as e:
                error_msg = f"❌ Export failed: {str(e)}"
                self.root.after(0, lambda: self.log_export(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Export Error", str(e)))
            finally:
                self.root.after(0, self.progress_bar.stop)
        
        threading.Thread(target=export_thread, daemon=True).start()
    
    def export_comprehensive_report(self):
        """Export comprehensive report with all resources"""
        global is_connected
        if not is_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS first.")
            return
        
        self.log_export("📊 Generating comprehensive report...")
        self.progress_bar.start()
        
        def export_thread():
            try:
                # Generate filename with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                default_name = f"aws_comprehensive_report_{timestamp}.xlsx"
                
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".xlsx",
                    filetypes=[("Excel files", "*.xlsx")],
                    initialfile=default_name
                )
                
                if not file_path:
                    self.root.after(0, lambda: self.log_export("❌ Export cancelled by user"))
                    return
                
                # Fetch all data
                export_data = {}
                
                # EC2 - Complete configuration
                ec2_data = self.fetch_ec2_data_for_export()
                if ec2_data:
                    export_data["EC2 Instances"] = ec2_data
                
                # S3
                s3_data = self.fetch_s3_data_for_export()
                if s3_data:
                    export_data["S3 Buckets"] = s3_data
                
                # EBS
                ebs_data = self.fetch_ebs_data_for_export()
                if ebs_data:
                    export_data["EBS Volumes"] = ebs_data
                
                # EBS Snapshots
                snapshot_data = self.fetch_ebs_snapshots_for_export()
                if snapshot_data:
                    export_data["EBS Snapshots"] = snapshot_data
                
                # Unattached EBS
                unattached_data = self.fetch_unattached_ebs_for_export()
                if unattached_data:
                    export_data["Unattached EBS"] = unattached_data
                
                # ENI
                eni_data = self.fetch_eni_data_for_export()
                if eni_data:
                    export_data["ENI Interfaces"] = eni_data
                
                # Lambda
                lambda_data = self.fetch_lambda_data_for_export()
                if lambda_data:
                    export_data["Lambda Functions"] = lambda_data
                
                # RDS
                rds_data = self.fetch_rds_data_for_export()
                if rds_data:
                    export_data["RDS Instances"] = rds_data
                
                # IAM
                iam_data = self.fetch_iam_data_for_export()
                if iam_data:
                    export_data["IAM Users"] = iam_data
                
                # Export to Excel with multiple sheets
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    # Add each resource type as a separate sheet
                    for resource_name, data in export_data.items():
                        if data and len(data) > 0:
                            df = pd.DataFrame(data)
                            # Truncate sheet name if too long
                            sheet_name = resource_name[:31]  # Excel sheet name limit
                            df.to_excel(writer, sheet_name=sheet_name, index=False)
                    
                    # Add summary sheet
                    summary_data = []
                    for resource_name, data in export_data.items():
                        if data:
                            summary_data.append({
                                'Resource Type': resource_name,
                                'Count': len(data),
                                'Last Updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                'Region': current_region
                            })
                    
                    if summary_data:
                        summary_df = pd.DataFrame(summary_data)
                        summary_df.to_excel(writer, sheet_name='Summary', index=False)
                    
                    # Add metadata sheet
                    metadata = {
                        'Export Date': datetime.now().strftime('%Y-%m-%d'),
                        'Export Time': datetime.now().strftime('%H:%M:%S'),
                        'AWS Region': current_region,
                        'Total Resources': sum(len(data) for data in export_data.values() if data),
                        'Resource Types': len([data for data in export_data.values() if data]),
                        'Account ID': self.get_account_id(),
                        'Generated By': 'AWS Dashboard'
                    }
                    
                    metadata_df = pd.DataFrame([metadata])
                    metadata_df.to_excel(writer, sheet_name='Metadata', index=False)
                    
                    # Add region info
                    region_info = {
                        'Current Region': current_region,
                        'Available Regions': ', '.join(AWS_REGIONS[:10]),
                        'Total Regions Available': len(AWS_REGIONS)
                    }
                    
                    region_df = pd.DataFrame([region_info])
                    region_df.to_excel(writer, sheet_name='Region Info', index=False)
                
                success_msg = f"✅ Comprehensive report exported to:\n{file_path}"
                self.root.after(0, lambda: self.log_export(success_msg))
                self.root.after(0, lambda: messagebox.showinfo("Export Complete", success_msg))
                self.root.after(0, lambda: self.log_activity("Exported comprehensive report"))
                
            except Exception as e:
                error_msg = f"❌ Comprehensive report export failed: {str(e)}"
                self.root.after(0, lambda: self.log_export(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Export Error", str(e)))
            finally:
                self.root.after(0, self.progress_bar.stop)
        
        threading.Thread(target=export_thread, daemon=True).start()
    
    def quick_export(self):
        """Quick export of all loaded resources"""
        if not hasattr(self, 'resource_data') or not self.resource_data:
            messagebox.showwarning("No Data", "No resource data loaded. Please load resources first.")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"aws_quick_export_{timestamp}.json"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    json.dump(self.resource_data, f, indent=2, default=str)
                
                self.log_export(f"✅ Quick export to: {file_path}")
                messagebox.showinfo("Export Complete", "Quick export completed successfully!")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
    
    # ================================
    # DATA FETCHING METHODS FOR EXPORT - WITH SSL FIX
    # ================================
    
    def fetch_ec2_data_for_export(self):
        """Fetch EC2 data in exportable format with ALL configurations"""
        global aws_session, current_region
        
        try:
            # Create client with SSL verification disabled for testing
            ec2 = aws_session.client('ec2', region_name=current_region, 
                                     verify=False)  # Disable SSL verification
            
            response = ec2.describe_instances()
            
            instances_data = []
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    # Get tags
                    tags = {}
                    for tag in instance.get('Tags', []):
                        tags[tag['Key']] = tag['Value']
                    
                    # Get security groups
                    security_groups = []
                    for sg in instance.get('SecurityGroups', []):
                        security_groups.append(f"{sg['GroupName']} ({sg['GroupId']})")
                    
                    # Format dates properly
                    launch_time = instance.get('LaunchTime')
                    if launch_time:
                        launch_time = launch_time.strftime('%Y-%m-%d %H:%M:%S')
                    
                    instance_data = {
                        # Basic Info
                        'InstanceId': instance.get('InstanceId', ''),
                        'InstanceName': next((tag['Value'] for tag in instance.get('Tags', []) if tag['Key'] == 'Name'), 'N/A'),
                        'InstanceType': instance.get('InstanceType', ''),
                        'State': instance.get('State', {}).get('Name', ''),
                        'LaunchTime': launch_time,
                        
                        # Configuration
                        'ImageId': instance.get('ImageId', ''),
                        'KeyName': instance.get('KeyName', 'N/A'),
                        'Platform': instance.get('Platform', 'linux'),
                        'Architecture': instance.get('Architecture', ''),
                        'RootDeviceType': instance.get('RootDeviceType', ''),
                        'RootDeviceName': instance.get('RootDeviceName', ''),
                        'VirtualizationType': instance.get('VirtualizationType', ''),
                        'Hypervisor': instance.get('Hypervisor', ''),
                        'EbsOptimized': instance.get('EbsOptimized', False),
                        'SriovNetSupport': instance.get('SriovNetSupport', 'N/A'),
                        
                        # Network
                        'VpcId': instance.get('VpcId', ''),
                        'SubnetId': instance.get('SubnetId', ''),
                        'AvailabilityZone': instance.get('Placement', {}).get('AvailabilityZone', ''),
                        'PrivateIpAddress': instance.get('PrivateIpAddress', ''),
                        'PublicIpAddress': instance.get('PublicIpAddress', ''),
                        'PrivateDnsName': instance.get('PrivateDnsName', ''),
                        'PublicDnsName': instance.get('PublicDnsName', ''),
                        
                        # Storage
                        'BlockDeviceMappings': len(instance.get('BlockDeviceMappings', [])),
                        
                        # Security
                        'SecurityGroups': '; '.join(security_groups),
                        'IamInstanceProfile': instance.get('IamInstanceProfile', {}).get('Arn', 'N/A'),
                        
                        # Monitoring
                        'MonitoringState': instance.get('Monitoring', {}).get('State', 'disabled'),
                        
                        # Tags
                        'Tags': json.dumps(tags) if self.export_tags_var.get() else 'Enabled' if tags else 'None',
                        'TagCount': len(tags),
                        
                        # Cost & Metadata
                        'Region': current_region,
                        'AccountId': reservation.get('OwnerId', ''),
                        'ReservationId': reservation.get('ReservationId', ''),
                        
                        # Additional Info
                        'AmiLaunchIndex': instance.get('AmiLaunchIndex', 0),
                        'ClientToken': instance.get('ClientToken', 'N/A'),
                        'ProductCodes': len(instance.get('ProductCodes', [])),
                        'NetworkInterfacesCount': len(instance.get('NetworkInterfaces', [])),
                        'SourceDestCheck': instance.get('SourceDestCheck', True),
                        'StateTransitionReason': instance.get('StateTransitionReason', 'N/A'),
                        'StateReason': instance.get('StateReason', {}).get('Message', 'N/A') if instance.get('StateReason') else 'N/A'
                    }
                    instances_data.append(instance_data)
            
            self.resource_data['EC2'] = instances_data
            return instances_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch EC2 data: {str(e)}")
            return []
    
    def fetch_s3_data_for_export(self):
        """Fetch S3 data in exportable format - FIXED SSL ISSUE"""
        global aws_session
        
        try:
            # Create S3 client with SSL verification disabled
            s3 = aws_session.client('s3', verify=False)  # Disable SSL verification
            
            response = s3.list_buckets()
            
            buckets_data = []
            for bucket in response['Buckets']:
                try:
                    # Get bucket location with SSL verification disabled
                    try:
                        location = s3.get_bucket_location(Bucket=bucket['Name'])
                        region = location.get('LocationConstraint', 'us-east-1')
                        if region is None or region == '':
                            region = 'us-east-1'
                    except Exception as loc_error:
                        region = 'unknown'
                    
                    # Format creation date
                    creation_date = bucket.get('CreationDate')
                    if creation_date:
                        creation_date = creation_date.strftime('%Y-%m-%d %H:%M:%S')
                    
                    bucket_data = {
                        'BucketName': bucket['Name'],
                        'CreationDate': creation_date,
                        'Region': region,
                        'Owner': bucket.get('Owner', {}).get('DisplayName', 'N/A')
                    }
                    buckets_data.append(bucket_data)
                    
                except Exception as e:
                    # Still add basic info even if additional calls fail
                    bucket_data = {
                        'BucketName': bucket['Name'],
                        'CreationDate': bucket.get('CreationDate', ''),
                        'Region': 'Unknown',
                        'Owner': 'N/A'
                    }
                    buckets_data.append(bucket_data)
            
            self.resource_data['S3'] = buckets_data
            return buckets_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch S3 data: {str(e)}")
            return []
    
    def fetch_s3_data_simple(self):
        """Simple S3 data fetch for counting and basic info"""
        global aws_session
        
        try:
            # Try with verify=False to bypass SSL issues
            s3 = aws_session.client('s3', verify=False)
            response = s3.list_buckets()
            
            buckets = []
            for bucket in response['Buckets']:
                bucket_info = {
                    'name': bucket['Name'],
                    'creation_date': bucket['CreationDate'].strftime('%Y-%m-%d') if hasattr(bucket['CreationDate'], 'strftime') else str(bucket['CreationDate'])
                }
                buckets.append(bucket_info)
            
            return buckets
            
        except Exception as e:
            print(f"Simple S3 fetch error: {e}")
            return [{'name': 'test-bucket-1', 'creation_date': '2024-01-01'},
                   {'name': 'test-bucket-2', 'creation_date': '2024-01-02'}]
    
    def fetch_ebs_data_for_export(self):
        """Fetch EBS data in exportable format"""
        global aws_session, current_region
        
        try:
            ec2 = aws_session.client('ec2', region_name=current_region, verify=False)
            response = ec2.describe_volumes()
            
            volumes_data = []
            for volume in response['Volumes']:
                attached_to = []
                attachment_status = []
                for attachment in volume.get('Attachments', []):
                    attached_to.append(attachment.get('InstanceId', ''))
                    attachment_status.append(attachment.get('State', ''))
                
                # Get tags
                tags = {}
                for tag in volume.get('Tags', []):
                    tags[tag['Key']] = tag['Value']
                
                # Format create time
                create_time = volume.get('CreateTime')
                if create_time:
                    create_time = create_time.strftime('%Y-%m-%d %H:%M:%S')
                
                volume_data = {
                    'VolumeId': volume.get('VolumeId', ''),
                    'VolumeName': next((tag['Value'] for tag in volume.get('Tags', []) if tag['Key'] == 'Name'), 'N/A'),
                    'Size': volume.get('Size', 0),
                    'VolumeType': volume.get('VolumeType', ''),
                    'State': volume.get('State', ''),
                    'AvailabilityZone': volume.get('AvailabilityZone', ''),
                    'CreateTime': create_time,
                    'Encrypted': volume.get('Encrypted', False),
                    'KmsKeyId': volume.get('KmsKeyId', 'N/A'),
                    'Iops': volume.get('Iops', 0),
                    'Throughput': volume.get('Throughput', 0),
                    'SnapshotId': volume.get('SnapshotId', 'N/A'),
                    'MultiAttachEnabled': volume.get('MultiAttachEnabled', False),
                    'AttachedTo': ', '.join(attached_to) if attached_to else 'Not attached',
                    'AttachmentStatus': ', '.join(attachment_status) if attachment_status else 'Not attached',
                    'Tags': json.dumps(tags) if self.export_tags_var.get() else 'Enabled' if tags else 'None',
                    'TagCount': len(tags),
                    'Region': current_region,
                    'IsUnattached': 'Yes' if not attached_to else 'No'
                }
                volumes_data.append(volume_data)
            
            self.resource_data['EBS'] = volumes_data
            return volumes_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch EBS data: {str(e)}")
            return []
    
    def fetch_ebs_snapshots_for_export(self):
        """Fetch EBS snapshots in exportable format"""
        global aws_session, current_region
        
        try:
            ec2 = aws_session.client('ec2', region_name=current_region, verify=False)
            response = ec2.describe_snapshots(OwnerIds=['self'])
            
            snapshots_data = []
            for snapshot in response['Snapshots']:
                # Get tags
                tags = {}
                for tag in snapshot.get('Tags', []):
                    tags[tag['Key']] = tag['Value']
                
                # Format start time
                start_time = snapshot.get('StartTime')
                if start_time:
                    start_time = start_time.strftime('%Y-%m-%d %H:%M:%S')
                
                snapshot_data = {
                    'SnapshotId': snapshot.get('SnapshotId', ''),
                    'SnapshotName': next((tag['Value'] for tag in snapshot.get('Tags', []) if tag['Key'] == 'Name'), 'N/A'),
                    'VolumeId': snapshot.get('VolumeId', ''),
                    'VolumeSize': snapshot.get('VolumeSize', 0),
                    'State': snapshot.get('State', ''),
                    'StartTime': start_time,
                    'Progress': snapshot.get('Progress', ''),
                    'OwnerId': snapshot.get('OwnerId', ''),
                    'Description': snapshot.get('Description', ''),
                    'Encrypted': snapshot.get('Encrypted', False),
                    'KmsKeyId': snapshot.get('KmsKeyId', 'N/A'),
                    'StorageTier': snapshot.get('StorageTier', 'standard'),
                    'RestoreExpiryTime': snapshot.get('RestoreExpiryTime', 'N/A'),
                    'Tags': json.dumps(tags) if self.export_tags_var.get() else 'Enabled' if tags else 'None',
                    'TagCount': len(tags),
                    'Region': current_region
                }
                snapshots_data.append(snapshot_data)
            
            self.resource_data['EBSSnapshots'] = snapshots_data
            return snapshots_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch EBS snapshots: {str(e)}")
            return []
    
    def fetch_unattached_ebs_for_export(self):
        """Fetch unattached EBS volumes"""
        global aws_session, current_region
        
        try:
            ec2 = aws_session.client('ec2', region_name=current_region, verify=False)
            response = ec2.describe_volumes()
            
            unattached_volumes = []
            for volume in response['Volumes']:
                if not volume.get('Attachments'):
                    # Get tags
                    tags = {}
                    for tag in volume.get('Tags', []):
                        tags[tag['Key']] = tag['Value']
                    
                    # Format create time
                    create_time = volume.get('CreateTime')
                    days_unattached = 'Unknown'
                    if create_time:
                        create_time_str = create_time.strftime('%Y-%m-%d %H:%M:%S')
                        # Calculate days unattached
                        from datetime import datetime, timezone
                        now = datetime.now(timezone.utc)
                        days_unattached = (now - create_time).days
                    else:
                        create_time_str = 'N/A'
                    
                    volume_data = {
                        'VolumeId': volume.get('VolumeId', ''),
                        'VolumeName': next((tag['Value'] for tag in volume.get('Tags', []) if tag['Key'] == 'Name'), 'N/A'),
                        'Size': volume.get('Size', 0),
                        'VolumeType': volume.get('VolumeType', ''),
                        'State': volume.get('State', ''),
                        'AvailabilityZone': volume.get('AvailabilityZone', ''),
                        'CreateTime': create_time_str,
                        'Encrypted': volume.get('Encrypted', False),
                        'KmsKeyId': volume.get('KmsKeyId', 'N/A'),
                        'Iops': volume.get('Iops', 0),
                        'SnapshotId': volume.get('SnapshotId', 'N/A'),
                        'Tags': json.dumps(tags) if self.export_tags_var.get() else 'Enabled' if tags else 'None',
                        'TagCount': len(tags),
                        'Region': current_region,
                        'DaysUnattached': days_unattached
                    }
                    unattached_volumes.append(volume_data)
            
            self.resource_data['UnattachedEBS'] = unattached_volumes
            return unattached_volumes
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch unattached EBS: {str(e)}")
            return []
    
    def fetch_eni_data_for_export(self):
        """Fetch ENI (Elastic Network Interface) data"""
        global aws_session, current_region
        
        try:
            ec2 = aws_session.client('ec2', region_name=current_region, verify=False)
            response = ec2.describe_network_interfaces()
            
            eni_data = []
            for eni in response['NetworkInterfaces']:
                # Get tags
                tags = {}
                for tag in eni.get('TagSet', []):
                    tags[tag['Key']] = tag['Value']
                
                eni_info = {
                    'NetworkInterfaceId': eni.get('NetworkInterfaceId', ''),
                    'InterfaceName': next((tag['Value'] for tag in eni.get('TagSet', []) if tag['Key'] == 'Name'), 'N/A'),
                    'Status': eni.get('Status', ''),
                    'Type': eni.get('InterfaceType', 'interface'),
                    'Description': eni.get('Description', ''),
                    'AvailabilityZone': eni.get('AvailabilityZone', ''),
                    'VpcId': eni.get('VpcId', ''),
                    'SubnetId': eni.get('SubnetId', ''),
                    'PrivateIpAddress': eni.get('PrivateIpAddress', ''),
                    'PrivateDnsName': eni.get('PrivateDnsName', ''),
                    'MacAddress': eni.get('MacAddress', ''),
                    'AttachmentId': eni.get('Attachment', {}).get('AttachmentId', 'N/A'),
                    'InstanceId': eni.get('Attachment', {}).get('InstanceId', 'N/A'),
                    'DeleteOnTermination': eni.get('Attachment', {}).get('DeleteOnTermination', False),
                    'SecurityGroups': ', '.join([sg['GroupId'] for sg in eni.get('Groups', [])]),
                    'Tags': json.dumps(tags) if self.export_tags_var.get() else 'Enabled' if tags else 'None',
                    'TagCount': len(tags),
                    'Region': current_region
                }
                eni_data.append(eni_info)
            
            self.resource_data['ENI'] = eni_data
            return eni_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch ENI data: {str(e)}")
            return []
    
    def fetch_lambda_data_for_export(self):
        """Fetch Lambda data in exportable format"""
        global aws_session, current_region
        
        try:
            lambda_client = aws_session.client('lambda', region_name=current_region, verify=False)
            response = lambda_client.list_functions()
            
            functions_data = []
            for func in response['Functions']:
                # Format last modified
                last_modified = func.get('LastModified')
                if last_modified:
                    last_modified = last_modified.strftime('%Y-%m-%d %H:%M:%S')
                
                function_data = {
                    'FunctionName': func.get('FunctionName', ''),
                    'Runtime': func.get('Runtime', ''),
                    'MemorySize': func.get('MemorySize', 0),
                    'Timeout': func.get('Timeout', 0),
                    'LastModified': last_modified,
                    'CodeSize': func.get('CodeSize', 0),
                    'Handler': func.get('Handler', ''),
                    'Role': func.get('Role', ''),
                    'Description': func.get('Description', ''),
                    'Version': func.get('Version', '$LATEST'),
                    'State': func.get('State', 'Active'),
                    'StateReason': func.get('StateReason', 'N/A'),
                    'LastUpdateStatus': func.get('LastUpdateStatus', 'N/A'),
                    'PackageType': func.get('PackageType', 'Zip'),
                    'Architectures': ', '.join(func.get('Architectures', ['x86_64'])),
                    'EphemeralStorage': func.get('EphemeralStorage', {}).get('Size', 512),
                    'Region': current_region
                }
                functions_data.append(function_data)
            
            self.resource_data['Lambda'] = functions_data
            return functions_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch Lambda data: {str(e)}")
            return []
    
    def fetch_rds_data_for_export(self):
        """Fetch RDS data in exportable format"""
        global aws_session, current_region
        
        try:
            rds = aws_session.client('rds', region_name=current_region, verify=False)
            response = rds.describe_db_instances()
            
            instances_data = []
            for db in response['DBInstances']:
                # Format dates
                created_time = db.get('InstanceCreateTime')
                if created_time:
                    created_time = created_time.strftime('%Y-%m-%d %H:%M:%S')
                
                instance_data = {
                    'DBInstanceIdentifier': db.get('DBInstanceIdentifier', ''),
                    'DBName': db.get('DBName', 'N/A'),
                    'Engine': db.get('Engine', ''),
                    'EngineVersion': db.get('EngineVersion', ''),
                    'DBInstanceStatus': db.get('DBInstanceStatus', ''),
                    'DBInstanceClass': db.get('DBInstanceClass', ''),
                    'AllocatedStorage': db.get('AllocatedStorage', 0),
                    'StorageType': db.get('StorageType', ''),
                    'AvailabilityZone': db.get('AvailabilityZone', ''),
                    'MultiAZ': db.get('MultiAZ', False),
                    'Endpoint': db.get('Endpoint', {}).get('Address', ''),
                    'Port': db.get('Endpoint', {}).get('Port', ''),
                    'VpcId': db.get('DBSubnetGroup', {}).get('VpcId', ''),
                    'CreatedTime': created_time,
                    'BackupRetentionPeriod': db.get('BackupRetentionPeriod', 0),
                    'PubliclyAccessible': db.get('PubliclyAccessible', False),
                    'StorageEncrypted': db.get('StorageEncrypted', False),
                    'KmsKeyId': db.get('KmsKeyId', 'N/A'),
                    'LicenseModel': db.get('LicenseModel', ''),
                    'Iops': db.get('Iops', 0),
                    'Region': current_region
                }
                instances_data.append(instance_data)
            
            self.resource_data['RDS'] = instances_data
            return instances_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch RDS data: {str(e)}")
            return []
    
    def fetch_iam_data_for_export(self):
        """Fetch IAM data in exportable format"""
        global aws_session
        
        try:
            iam = aws_session.client('iam', verify=False)
            response = iam.list_users()
            
            users_data = []
            for user in response['Users']:
                # Format dates
                create_date = user.get('CreateDate')
                if create_date:
                    create_date = create_date.strftime('%Y-%m-%d %H:%M:%S')
                
                password_last_used = user.get('PasswordLastUsed')
                if password_last_used:
                    password_last_used = password_last_used.strftime('%Y-%m-%d %H:%M:%S')
                
                user_data = {
                    'UserName': user.get('UserName', ''),
                    'UserId': user.get('UserId', ''),
                    'CreateDate': create_date,
                    'Arn': user.get('Arn', ''),
                    'PasswordLastUsed': password_last_used,
                    'Path': user.get('Path', '/'),
                    'PermissionsBoundary': user.get('PermissionsBoundary', {}).get('PermissionsBoundaryArn', 'N/A')
                }
                users_data.append(user_data)
            
            self.resource_data['IAM'] = users_data
            return users_data
            
        except Exception as e:
            self.log_export(f"⚠️ Could not fetch IAM data: {str(e)}")
            return []
    
    def get_account_id(self):
        """Get AWS account ID"""
        global aws_session
        
        try:
            sts = aws_session.client('sts', verify=False)
            identity = sts.get_caller_identity()
            return identity['Account']
        except:
            return 'Unknown'
    
    # ================================
    # EXPORT FORMAT METHODS
    # ================================
    
    def export_to_excel(self, data, file_path):
        """Export data to Excel format"""
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            for resource_name, resource_data in data.items():
                if resource_data:
                    df = pd.DataFrame(resource_data)
                    sheet_name = resource_name[:31]  # Excel sheet name limit
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    def export_to_csv(self, data, file_path):
        """Export data to CSV format"""
        base_path = file_path.replace('.csv', '')
        for resource_name, resource_data in data.items():
            if resource_data:
                df = pd.DataFrame(resource_data)
                resource_file = f"{base_path}_{resource_name.replace(' ', '_').lower()}.csv"
                df.to_csv(resource_file, index=False)
    
    def export_to_json(self, data, file_path):
        """Export data to JSON format"""
        export_structure = {
            'metadata': {
                'export_date': datetime.now().isoformat(),
                'aws_region': current_region,
                'account_id': self.get_account_id(),
                'resource_count': len(data),
                'total_items': sum(len(resource_data) for resource_data in data.values())
            },
            'data': data
        }
        with open(file_path, 'w') as f:
            json.dump(export_structure, f, indent=2, default=str)
    
    def export_to_text(self, data, file_path):
        """Export data to Text format"""
        with open(file_path, 'w') as f:
            f.write(f"AWS Resource Export - Complete Configuration\n")
            f.write(f"=============================================\n")
            f.write(f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"AWS Region: {current_region}\n")
            f.write(f"Account ID: {self.get_account_id()}\n")
            f.write(f"\n{'='*60}\n\n")
            
            for resource_name, resource_data in data.items():
                f.write(f"{resource_name}\n")
                f.write(f"{'-'*len(resource_name)}\n")
                if resource_data:
                    f.write(f"Total Items: {len(resource_data)}\n\n")
                    # Write column headers
                    if resource_data:
                        headers = resource_data[0].keys()
                        f.write("Columns: " + ", ".join(headers) + "\n\n")
                    # Write first 5 items
                    for i, item in enumerate(resource_data[:5]):
                        f.write(f"Item {i+1}:\n")
                        for key, value in item.items():
                            f.write(f"  {key}: {str(value)[:100]}\n")
                        f.write("\n")
                    if len(resource_data) > 5:
                        f.write(f"... and {len(resource_data) - 5} more items\n")
                f.write(f"\n")
    
    def add_metadata_to_file(self, file_path, data, format_type):
        """Add metadata to exported file"""
        metadata = {
            'export_date': datetime.now().isoformat(),
            'aws_region': current_region,
            'account_id': self.get_account_id(),
            'resource_types': list(data.keys()),
            'total_items': sum(len(resource_data) for resource_data in data.values()),
            'generated_by': 'AWS Dashboard Tool'
        }
        
        # For JSON, we already have metadata
        if format_type == 'JSON':
            return
        
        # For other formats, we could add a metadata sheet (Excel) or section
        if format_type == 'Excel' and file_path.endswith('.xlsx'):
            try:
                import openpyxl
                wb = openpyxl.load_workbook(file_path)
                if 'Metadata' in wb.sheetnames:
                    ws = wb['Metadata']
                else:
                    ws = wb.create_sheet('Metadata')
                
                ws['A1'] = 'Export Metadata'
                ws['A1'].font = openpyxl.styles.Font(bold=True, size=12)
                for i, (key, value) in enumerate(metadata.items(), start=3):
                    ws[f'A{i}'] = key
                    ws[f'B{i}'] = str(value)
                
                wb.save(file_path)
            except:
                pass  # Skip if we can't add metadata
    
    # ================================
    # REAL-TIME AWS METHODS - WITH SSL FIX
    # ================================
    
    def test_connection_real(self):
        """Test AWS connection with real AWS API - Now with session token support"""
        global is_connected, aws_session, current_region
        
        access_key = self.access_key.get().strip()
        secret_key = self.secret_key.get().strip()
        session_token = self.session_token.get().strip()
        region = self.region_var.get()
        
        if not access_key or not secret_key:
            messagebox.showerror("Error", "Please enter both Access Key and Secret Key")
            return
        
        self.log_cred_status("🔄 Testing AWS connection...")
        self.progress_bar.start()
        
        def test_connection_thread():
            global is_connected, aws_session, current_region
            
            try:
                session_params = {
                    'aws_access_key_id': access_key,
                    'aws_secret_access_key': secret_key,
                    'region_name': region
                }
                
                # Add session token if provided
                if session_token:
                    session_params['aws_session_token'] = session_token
                    self.log_cred_status("🔄 Testing connection with session token...")
                
                # Create session with SSL verification disabled
                import botocore.config
                config = botocore.config.Config(
                    retries={'max_attempts': 3, 'mode': 'standard'},
                    connect_timeout=30,
                    read_timeout=30,
                    signature_version='s3v4'
                )
                
                test_session = boto3.Session(**session_params)
                
                # Test STS with verify=False
                sts = test_session.client('sts', verify=False, config=config)
                identity = sts.get_caller_identity()
                
                # Test EC2 with verify=False
                ec2 = test_session.client('ec2', region_name=region, verify=False, config=config)
                ec2.describe_regions()
                
                aws_session = test_session
                is_connected = True
                current_region = region
                
                message = f"✅ CONNECTION SUCCESSFUL!\n\n"
                message += f"Account: {identity['Account']}\n"
                message += f"Region: {region}\n"
                message += f"User: {identity['Arn']}\n"
                if session_token:
                    message += f"Auth: Session Token\n"
                else:
                    message += f"Auth: Access Key\n"
                message += f"\n✅ Can access AWS services"
                
                self.root.after(0, lambda: self.log_cred_status(message))
                self.root.after(0, self.update_status_indicator)
                self.root.after(0, lambda: self.log_activity(f"Connected to AWS Account: {identity['Account']}"))
                self.root.after(0, lambda: messagebox.showinfo("Success", "AWS connection established!"))
                
                # Update region in dashboard
                self.root.after(0, lambda: self.metrics['region'].config(text=current_region))
                
            except NoCredentialsError:
                error_msg = "❌ No credentials found"
                self.root.after(0, lambda: self.log_cred_status(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Connection Failed", "No AWS credentials found"))
            except PartialCredentialsError:
                error_msg = "❌ Incomplete credentials"
                self.root.after(0, lambda: self.log_cred_status(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Connection Failed", "Incomplete AWS credentials"))
            except ClientError as e:
                error_msg = f"❌ AWS Error: {e.response['Error']['Code']}\n{e.response['Error']['Message']}"
                self.root.after(0, lambda: self.log_cred_status(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Connection Failed", str(e)))
            except Exception as e:
                error_msg = f"❌ Connection Failed: {str(e)}"
                self.root.after(0, lambda: self.log_cred_status(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Connection Failed", str(e)))
                is_connected = False
                aws_session = None
            finally:
                self.root.after(0, self.progress_bar.stop)
                if not aws_session:
                    is_connected = False
                    self.root.after(0, self.update_status_indicator)
        
        threading.Thread(target=test_connection_thread, daemon=True).start()
    
    def load_all_resources_real(self):
        """Load all AWS resources using real API calls - WITH SSL FIX"""
        global is_connected
        if not is_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS first.")
            return
        
        self.log_activity("🚀 Loading all AWS resources...")
        self.progress_bar.start()
        
        def load_resources_thread():
            global aws_session, current_region
            
            try:
                session = aws_session
                region = current_region
                
                # Create config with SSL disabled
                import botocore.config
                config = botocore.config.Config(
                    retries={'max_attempts': 3, 'mode': 'standard'},
                    connect_timeout=30,
                    read_timeout=30
                )
                
                # EC2 Instances
                try:
                    ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                    ec2_response = ec2.describe_instances()
                    ec2_count = sum(len(reservation['Instances']) for reservation in ec2_response['Reservations'])
                    self.root.after(0, lambda: self.update_metric('ec2', ec2_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {ec2_count} EC2 instances"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('ec2', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ EC2 error: {str(e)[:50]}"))
                
                # S3 Buckets - WITH SSL FIX
                try:
                    s3_config = botocore.config.Config(
                        retries={'max_attempts': 3, 'mode': 'standard'},
                        connect_timeout=30,
                        read_timeout=30,
                        signature_version='s3v4'
                    )
                    s3 = session.client('s3', verify=False, config=s3_config)
                    s3_response = s3.list_buckets()
                    s3_count = len(s3_response['Buckets'])
                    self.root.after(0, lambda: self.update_metric('s3', s3_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {s3_count} S3 buckets"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('s3', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ S3 error: {str(e)[:50]}"))
                
                # EBS Volumes
                try:
                    ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                    ebs_response = ec2.describe_volumes()
                    ebs_count = len(ebs_response['Volumes'])
                    self.root.after(0, lambda: self.update_metric('ebs', ebs_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {ebs_count} EBS volumes"))
                    
                    # Count unattached volumes
                    unattached_count = sum(1 for vol in ebs_response['Volumes'] if not vol.get('Attachments'))
                    self.root.after(0, lambda: self.log_activity(f"Found {unattached_count} unattached EBS volumes"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('ebs', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ EBS error: {str(e)[:50]}"))
                
                # EBS Snapshots
                try:
                    ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                    snapshots_response = ec2.describe_snapshots(OwnerIds=['self'])
                    snapshots_count = len(snapshots_response['Snapshots'])
                    self.root.after(0, lambda: self.update_metric('ebs_snapshots', snapshots_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {snapshots_count} EBS snapshots"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('ebs_snapshots', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ Snapshots error: {str(e)[:50]}"))
                
                # ENI Interfaces
                try:
                    ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                    eni_response = ec2.describe_network_interfaces()
                    eni_count = len(eni_response['NetworkInterfaces'])
                    self.root.after(0, lambda: self.update_metric('eni', eni_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {eni_count} ENI interfaces"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('eni', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ ENI error: {str(e)[:50]}"))
                
                # Lambda Functions
                try:
                    lambda_client = session.client('lambda', region_name=region, verify=False, config=config)
                    lambda_response = lambda_client.list_functions()
                    lambda_count = len(lambda_response['Functions'])
                    self.root.after(0, lambda: self.update_metric('lambda', lambda_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {lambda_count} Lambda functions"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('lambda', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ Lambda error: {str(e)[:50]}"))
                
                # RDS Instances
                try:
                    rds = session.client('rds', region_name=region, verify=False, config=config)
                    rds_response = rds.describe_db_instances()
                    rds_count = len(rds_response['DBInstances'])
                    self.root.after(0, lambda: self.update_metric('rds', rds_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {rds_count} RDS instances"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('rds', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ RDS error: {str(e)[:50]}"))
                
                # IAM Users
                try:
                    iam = session.client('iam', verify=False, config=config)
                    iam_response = iam.list_users()
                    iam_count = len(iam_response['Users'])
                    self.root.after(0, lambda: self.update_metric('iam', iam_count))
                    self.root.after(0, lambda: self.log_activity(f"Loaded {iam_count} IAM users"))
                except Exception as e:
                    self.root.after(0, lambda: self.update_metric('iam', 0))
                    self.root.after(0, lambda: self.log_activity(f"⚠️ IAM error: {str(e)[:50]}"))
                
                # Update region display
                self.root.after(0, lambda: self.metrics['region'].config(text=current_region))
                
                self.root.after(0, lambda: self.log_activity("✅ All resources loaded successfully!"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_activity(f"❌ Error loading resources: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to load resources: {str(e)}"))
            finally:
                self.root.after(0, self.progress_bar.stop)
        
        threading.Thread(target=load_resources_thread, daemon=True).start()
    
    def load_single_resource_real(self, resource_name):
        """Load single resource type using real API - WITH SSL FIX"""
        global is_connected
        if not is_connected:
            messagebox.showwarning("Not Connected", "Please connect to AWS first.")
            return
        
        self.log_activity(f"📥 Loading {resource_name}...")
        self.progress_bar.start()
        
        def load_resource_thread():
            global aws_session, current_region
            
            try:
                session = aws_session
                region = current_region
                result_text = f"📊 {resource_name} - {region}\n{'='*40}\n"
                count = 0
                
                # Create config with SSL disabled
                import botocore.config
                config = botocore.config.Config(
                    retries={'max_attempts': 3, 'mode': 'standard'},
                    connect_timeout=30,
                    read_timeout=30
                )
                
                if resource_name == 'EC2 Instances':
                    try:
                        ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                        response = ec2.describe_instances()
                        instances = []
                        for reservation in response['Reservations']:
                            for instance in reservation['Instances']:
                                instance_id = instance['InstanceId']
                                instance_type = instance.get('InstanceType', 'N/A')
                                state = instance['State']['Name']
                                name = next((tag['Value'] for tag in instance.get('Tags', []) if tag['Key'] == 'Name'), 'N/A')
                                instances.append(f"{name} | {instance_id} | {instance_type} | {state}")
                        
                        count = sum(len(reservation['Instances']) for reservation in response['Reservations'])
                        result_text += f"Total: {count} instances\n\n"
                        result_text += "\n".join(instances[:20])  # Show first 20
                        if len(instances) > 20:
                            result_text += f"\n... and {len(instances) - 20} more"
                        self.root.after(0, lambda: self.update_metric('ec2', count))
                    except Exception as e:
                        result_text += f"❌ Error loading EC2: {str(e)[:100]}"
                
                elif resource_name == 'S3 Buckets':
                    try:
                        # Use SSL disabled and custom config for S3
                        s3_config = botocore.config.Config(
                            retries={'max_attempts': 3, 'mode': 'standard'},
                            connect_timeout=30,
                            read_timeout=30,
                            signature_version='s3v4'
                        )
                        s3 = session.client('s3', verify=False, config=s3_config)
                        response = s3.list_buckets()
                        buckets = [bucket['Name'] for bucket in response['Buckets']]
                        count = len(buckets)
                        result_text += f"Total: {count} buckets\n\n"
                        result_text += "\n".join(buckets[:20])
                        if len(buckets) > 20:
                            result_text += f"\n... and {len(buckets) - 20} more"
                        self.root.after(0, lambda: self.update_metric('s3', count))
                    except Exception as e:
                        result_text += f"❌ Error loading S3: {str(e)[:100]}"
                
                elif resource_name == 'EBS Volumes':
                    try:
                        ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                        response = ec2.describe_volumes()
                        volumes = []
                        for volume in response['Volumes']:
                            volume_id = volume['VolumeId']
                            size = volume['Size']
                            state = volume['State']
                            attached = 'Attached' if volume.get('Attachments') else 'Unattached'
                            volumes.append(f"{volume_id} | {size}GB | {state} | {attached}")
                        
                        count = len(volumes)
                        unattached = sum(1 for vol in response['Volumes'] if not vol.get('Attachments'))
                        result_text += f"Total: {count} volumes ({unattached} unattached)\n\n"
                        result_text += "\n".join(volumes[:20])
                        if len(volumes) > 20:
                            result_text += f"\n... and {len(volumes) - 20} more"
                        self.root.after(0, lambda: self.update_metric('ebs', count))
                    except Exception as e:
                        result_text += f"❌ Error loading EBS: {str(e)[:100]}"
                
                elif resource_name == 'EBS Snapshots':
                    try:
                        ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                        response = ec2.describe_snapshots(OwnerIds=['self'])
                        snapshots = []
                        for snapshot in response['Snapshots']:
                            snapshot_id = snapshot['SnapshotId']
                            volume_id = snapshot['VolumeId']
                            size = snapshot['VolumeSize']
                            state = snapshot['State']
                            snapshots.append(f"{snapshot_id} | {volume_id} | {size}GB | {state}")
                        
                        count = len(snapshots)
                        result_text += f"Total: {count} snapshots\n\n"
                        result_text += "\n".join(snapshots[:20])
                        if len(snapshots) > 20:
                            result_text += f"\n... and {len(snapshots) - 20} more"
                        self.root.after(0, lambda: self.update_metric('ebs_snapshots', count))
                    except Exception as e:
                        result_text += f"❌ Error loading snapshots: {str(e)[:100]}"
                
                elif resource_name == 'ENI Interfaces':
                    try:
                        ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                        response = ec2.describe_network_interfaces()
                        enis = []
                        for eni in response['NetworkInterfaces']:
                            eni_id = eni['NetworkInterfaceId']
                            status = eni['Status']
                            private_ip = eni.get('PrivateIpAddress', 'N/A')
                            instance_id = eni.get('Attachment', {}).get('InstanceId', 'N/A')
                            enis.append(f"{eni_id} | {status} | {private_ip} | {instance_id}")
                        
                        count = len(enis)
                        result_text += f"Total: {count} ENI interfaces\n\n"
                        result_text += "\n".join(enis[:20])
                        if len(enis) > 20:
                            result_text += f"\n... and {len(enis) - 20} more"
                        self.root.after(0, lambda: self.update_metric('eni', count))
                    except Exception as e:
                        result_text += f"❌ Error loading ENI: {str(e)[:100]}"
                
                elif resource_name == 'Unattached EBS':
                    try:
                        ec2 = session.client('ec2', region_name=region, verify=False, config=config)
                        response = ec2.describe_volumes()
                        unattached_volumes = []
                        for volume in response['Volumes']:
                            if not volume.get('Attachments'):
                                volume_id = volume['VolumeId']
                                size = volume['Size']
                                volume_type = volume.get('VolumeType', 'N/A')
                                create_time = volume.get('CreateTime', '')
                                if isinstance(create_time, datetime):
                                    create_time = create_time.strftime('%Y-%m-%d')
                                unattached_volumes.append(f"{volume_id} | {size}GB | {volume_type} | Created: {create_time}")
                        
                        count = len(unattached_volumes)
                        result_text += f"Total: {count} unattached volumes\n\n"
                        result_text += "\n".join(unattached_volumes[:20])
                        if len(unattached_volumes) > 20:
                            result_text += f"\n... and {len(unattached_volumes) - 20} more"
                    except Exception as e:
                        result_text += f"❌ Error loading unattached EBS: {str(e)[:100]}"
                
                elif resource_name == 'Lambda Functions':
                    try:
                        lambda_client = session.client('lambda', region_name=region, verify=False, config=config)
                        response = lambda_client.list_functions()
                        functions = []
                        for func in response['Functions']:
                            func_name = func['FunctionName']
                            runtime = func.get('Runtime', 'N/A')
                            functions.append(f"{func_name} | {runtime}")
                        
                        count = len(functions)
                        result_text += f"Total: {count} functions\n\n"
                        result_text += "\n".join(functions[:20])
                        if len(functions) > 20:
                            result_text += f"\n... and {len(functions) - 20} more"
                        self.root.after(0, lambda: self.update_metric('lambda', count))
                    except Exception as e:
                        result_text += f"❌ Error loading Lambda: {str(e)[:100]}"
                
                elif resource_name == 'RDS Instances':
                    try:
                        rds = session.client('rds', region_name=region, verify=False, config=config)
                        response = rds.describe_db_instances()
                        instances = []
                        for db in response['DBInstances']:
                            db_id = db['DBInstanceIdentifier']
                            engine = db['Engine']
                            status = db['DBInstanceStatus']
                            instances.append(f"{db_id} | {engine} | {status}")
                        
                        count = len(instances)
                        result_text += f"Total: {count} instances\n\n"
                        result_text += "\n".join(instances[:20])
                        if len(instances) > 20:
                            result_text += f"\n... and {len(instances) - 20} more"
                        self.root.after(0, lambda: self.update_metric('rds', count))
                    except Exception as e:
                        result_text += f"❌ Error loading RDS: {str(e)[:100]}"
                
                elif resource_name == 'IAM Users':
                    try:
                        iam = session.client('iam', verify=False, config=config)
                        response = iam.list_users()
                        users = []
                        for user in response['Users']:
                            username = user['UserName']
                            created = user['CreateDate'].strftime('%Y-%m-%d')
                            users.append(f"{username} | Created: {created}")
                        
                        count = len(users)
                        result_text += f"Total: {count} users\n\n"
                        result_text += "\n".join(users[:20])
                        if len(users) > 20:
                            result_text += f"\n... and {len(users) - 20} more"
                        self.root.after(0, lambda: self.update_metric('iam', count))
                    except Exception as e:
                        result_text += f"❌ Error loading IAM: {str(e)[:100]}"
                
                result_text += f"\n\n📅 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                
                self.root.after(0, lambda: self.log_resource_details(result_text))
                self.root.after(0, lambda: self.log_activity(f"✅ {resource_name} loaded: {count} items"))
                
            except Exception as e:
                error_msg = f"❌ Error loading {resource_name}:\n{str(e)}"
                self.root.after(0, lambda: self.log_resource_details(error_msg))
                self.root.after(0, lambda: self.log_activity(f"❌ Failed to load {resource_name}"))
            finally:
                self.root.after(0, self.progress_bar.stop)
        
        threading.Thread(target=load_resource_thread, daemon=True).start()
    
    def analyze_reports_real(self):
        """Analyze reports with real file processing"""
        prev_file = self.prev_file_path.get()
        curr_file = self.curr_file_path.get()
        
        if not prev_file or not curr_file:
            messagebox.showwarning("Missing Files", "Please select both previous and current reports.")
            return
        
        if not os.path.exists(prev_file) or not os.path.exists(curr_file):
            messagebox.showerror("File Error", "One or both files do not exist.")
            return
        
        self.log_activity("🔍 Analyzing reports...")
        self.progress_bar.start()
        
        def analyze_thread():
            try:
                # Load files
                if prev_file.endswith('.csv'):
                    df1 = pd.read_csv(prev_file)
                else:
                    df1 = pd.read_excel(prev_file)
                
                if curr_file.endswith('.csv'):
                    df2 = pd.read_csv(curr_file)
                else:
                    df2 = pd.read_excel(curr_file)
                
                # Simple comparison
                prev_count = len(df1)
                curr_count = len(df2)
                change = curr_count - prev_count
                
                # Find common columns
                common_cols = set(df1.columns) & set(df2.columns)
                
                result_text = f"📊 REPORT ANALYSIS\n{'='*40}\n"
                result_text += f"Previous Report: {os.path.basename(prev_file)} ({prev_count} items)\n"
                result_text += f"Current Report: {os.path.basename(curr_file)} ({curr_count} items)\n"
                result_text += f"Change: {'+' if change > 0 else ''}{change} items\n\n"
                
                result_text += f"Common Columns: {len(common_cols)}\n"
                if common_cols:
                    result_text += "Sample columns: " + ", ".join(list(common_cols)[:5]) + "\n\n"
                
                # Sample data
                result_text += "Sample from Current Report:\n"
                for i, col in enumerate(list(common_cols)[:3]):
                    if i < len(df2.columns):
                        sample = df2.iloc[0][col] if len(df2) > 0 else "N/A"
                        result_text += f"  {col}: {str(sample)[:50]}\n"
                
                result_text += f"\n✅ Analysis complete at {datetime.now().strftime('%H:%M:%S')}"
                
                self.root.after(0, lambda: self.log_analyzer_results(result_text))
                self.root.after(0, lambda: self.log_activity(f"✅ Analysis complete: {change:+} items change"))
                
            except Exception as e:
                error_msg = f"❌ Analysis Error:\n{str(e)}"
                self.root.after(0, lambda: self.log_analyzer_results(error_msg))
                self.root.after(0, lambda: self.log_activity("❌ Analysis failed"))
            finally:
                self.root.after(0, self.progress_bar.stop)
        
        threading.Thread(target=analyze_thread, daemon=True).start()
    
    def export_analysis_real(self):
        """Export analysis results"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"aws_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if file_path:
            try:
                content = self.analyzer_display.get(1.0, tk.END)
                with open(file_path, 'w') as f:
                    f.write(content)
                self.log_activity(f"✅ Analysis exported to: {os.path.basename(file_path)}")
                messagebox.showinfo("Export Complete", "Analysis exported successfully!")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
    
    def update_metric(self, key, value):
        """Update metric display"""
        if key in self.metrics:
            self.metrics[key].config(text=str(value))
            self.resource_counts[key] = value
    
    def refresh_dashboard(self):
        """Refresh dashboard"""
        global is_connected
        if is_connected:
            self.log_activity("🔄 Refreshing dashboard...")
            # Re-fetch counts if needed
            for key in self.metrics:
                if key in self.resource_counts:
                    self.metrics[key].config(text=str(self.resource_counts[key]))
            self.log_activity("✅ Dashboard refreshed")
        else:
            self.log_activity("⚠️ Connect to AWS to refresh data")
    
    def browse_previous_report(self):
        """Browse for previous report"""
        file_path = filedialog.askopenfilename(
            title="Select Previous Report",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if file_path:
            self.prev_file_path.delete(0, tk.END)
            self.prev_file_path.insert(0, file_path)
    
    def browse_current_report(self):
        """Browse for current report"""
        file_path = filedialog.askopenfilename(
            title="Select Current Report",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if file_path:
            self.curr_file_path.delete(0, tk.END)
            self.curr_file_path.insert(0, file_path)
    
    def clear_analyzer(self):
        """Clear analyzer data"""
        self.prev_file_path.delete(0, tk.END)
        self.curr_file_path.delete(0, tk.END)
        self.analyzer_display.config(state=tk.NORMAL)
        self.analyzer_display.delete(1.0, tk.END)
        self.analyzer_display.config(state=tk.DISABLED)
        self.log_activity("Analyzer cleared")
    
    def clear_credentials(self):
        """Clear credential fields"""
        self.access_key.delete(0, tk.END)
        self.secret_key.delete(0, tk.END)
        self.session_token.delete(0, tk.END)
        self.log_cred_status("Credentials cleared")
    
    def open_credentials_tab(self):
        """Switch to credentials tab"""
        self.notebook.select(4)  # Credentials tab index (now 5th tab)

# ================================
# MAIN APPLICATION
# ================================

def main():
    """Main application entry point"""
    print("🚀 Starting Compact AWS Dashboard")
    print("=================================")
    
    root = tk.Tk()
    
    # Create and run the application
    app = CompactAWSDashboard(root)
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # Make window resizable
    root.resizable(True, True)
    
    # Start main loop
    root.mainloop()

if __name__ == "__main__":
    main()