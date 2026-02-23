// Advanced ClimateRisk AI Dashboard Interactions

class ClimateRiskDashboard {
    constructor() {
        this.currentRiskScore = 76;
        this.mapMarkers = [];
        this.chartInstances = {};
        this.isAnimating = false;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.initializeAnimations();
        this.setupDataVisualizations();
        this.loadSampleData();
    }

    setupEventListeners() {
        // Navigation tab switching
        const navTabs = document.querySelectorAll('.nav-tab');
        navTabs.forEach(tab => {
            tab.addEventListener('click', (e) => this.switchTab(e.target));
        });

        // Risk analysis button
        const analyzeBtn = document.querySelector('.analyze-btn');
        if (analyzeBtn) {
            analyzeBtn.addEventListener('click', () => this.performRiskAnalysis());
        }

        // Export button
        const exportBtn = document.querySelector('.export-btn');
        if (exportBtn) {
            exportBtn.addEventListener('click', () => this.exportRiskReport());
        }

        // Map interactions
        this.setupMapInteractions();

        // Search functionality
        const searchInput = document.querySelector('.search-input');
        if (searchInput) {
            searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.performLocationSearch(searchInput.value);
                }
            });
        }
    }

    switchTab(selectedTab) {
        // Remove active class from all tabs
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        
        // Add active class to selected tab
        selectedTab.classList.add('active');
        
        // Animate tab content transition
        this.animateTabTransition(selectedTab.textContent.trim());
    }

    animateTabTransition(tabName) {
        const contentAreas = document.querySelectorAll('.sidebar, .analytics-panel');
        contentAreas.forEach(area => {
            area.style.opacity = '0.7';
            area.style.transform = 'translateY(10px)';
        });

        setTimeout(() => {
            contentAreas.forEach(area => {
                area.style.opacity = '1';
                area.style.transform = 'translateY(0)';
                area.style.transition = 'all 0.3s ease';
            });
        }, 150);
    }

    performRiskAnalysis() {
        if (this.isAnimating) return;
        this.isAnimating = true;

        // Show loading state
        const analyzeBtn = document.querySelector('.analyze-btn');
        const originalText = analyzeBtn.innerHTML;
        analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
        analyzeBtn.disabled = true;

        // Simulate analysis process
        setTimeout(() => {
            this.updateRiskScore(Math.floor(Math.random() * 40) + 40);
            analyzeBtn.innerHTML = originalText;
            analyzeBtn.disabled = false;
            this.isAnimating = false;
            
            // Show success notification
            this.showNotification('Risk analysis completed successfully', 'success');
        }, 2000);
    }

    updateRiskScore(newScore) {
        const gaugeValue = document.querySelector('.gauge-value');
        const riskLabel = document.querySelector('.risk-label');
        
        // Animate the gauge
        this.animateGaugeValue(this.currentRiskScore, newScore);
        
        // Update risk label and color
        if (newScore < 30) {
            riskLabel.textContent = 'LOW RISK';
            riskLabel.style.color = '#06d6a0';
        } else if (newScore < 70) {
            riskLabel.textContent = 'MODERATE RISK';
            riskLabel.style.color = '#ffd166';
        } else {
            riskLabel.textContent = 'HIGH RISK';
            riskLabel.style.color = '#ff4d6d';
        }
        
        this.currentRiskScore = newScore;
    }

    animateGaugeValue(from, to) {
        const gaugeValue = document.querySelector('.gauge-value');
        const duration = 1000;
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Ease out function
            const easeProgress = 1 - Math.pow(1 - progress, 3);
            const currentValue = Math.round(from + (to - from) * easeProgress);
            
            gaugeValue.textContent = currentValue;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    setupMapInteractions() {
        const mapContainer = document.querySelector('.map-container');
        if (!mapContainer) return;

        // Add mouse move parallax effect
        mapContainer.addEventListener('mousemove', (e) => {
            const rect = mapContainer.getBoundingClientRect();
            const x = (e.clientX - rect.left) / rect.width;
            const y = (e.clientY - rect.top) / rect.height;
            
            const markers = document.querySelectorAll('.property-marker, .map-marker');
            markers.forEach(marker => {
                const intensity = 0.02;
                marker.style.transform = `translate(${(x - 0.5) * intensity * 100}px, ${(y - 0.5) * intensity * 100}px)`;
            });
        });

        // Reset on mouse leave
        mapContainer.addEventListener('mouseleave', () => {
            const markers = document.querySelectorAll('.property-marker, .map-marker');
            markers.forEach(marker => {
                marker.style.transform = 'translate(0, 0)';
            });
        });
    }

    performLocationSearch(query) {
        if (!query.trim()) return;

        // Show loading state
        const searchInput = document.querySelector('.search-input');
        const originalPlaceholder = searchInput.placeholder;
        searchInput.placeholder = 'Searching...';
        searchInput.disabled = true;

        // Simulate API call
        setTimeout(() => {
            // Add new marker to map
            this.addMapMarker();
            
            // Update UI
            searchInput.placeholder = originalPlaceholder;
            searchInput.disabled = false;
            searchInput.value = '';
            
            this.showNotification(`Found location: ${query}`, 'info');
        }, 1500);
    }

    addMapMarker() {
        const mapContainer = document.querySelector('.satellite-map');
        if (!mapContainer) return;

        const marker = document.createElement('div');
        marker.className = 'map-marker';
        marker.style.left = `${Math.random() * 80 + 10}%`;
        marker.style.top = `${Math.random() * 80 + 10}%`;
        
        // Add click interaction
        marker.addEventListener('click', (e) => {
            e.stopPropagation();
            this.showMarkerDetails(marker);
        });

        mapContainer.appendChild(marker);
        this.mapMarkers.push(marker);

        // Animate entrance
        marker.style.opacity = '0';
        marker.style.transform = 'scale(0)';
        setTimeout(() => {
            marker.style.transition = 'all 0.3s cubic-bezier(0.23, 1, 0.32, 1)';
            marker.style.opacity = '1';
            marker.style.transform = 'scale(1)';
        }, 50);
    }

    showMarkerDetails(marker) {
        // Remove existing popups
        document.querySelectorAll('.marker-popup').forEach(popup => popup.remove());

        const popup = document.createElement('div');
        popup.className = 'marker-popup';
        popup.innerHTML = `
            <div class="popup-title">Property Risk Assessment</div>
            <div class="popup-score">${Math.floor(Math.random() * 60) + 30}</div>
            <div class="popup-risk">Flood Risk Score</div>
        `;

        // Position popup near marker
        const rect = marker.getBoundingClientRect();
        const containerRect = document.querySelector('.satellite-map').getBoundingClientRect();
        popup.style.left = `${((rect.left - containerRect.left) / containerRect.width) * 100 + 5}%`;
        popup.style.top = `${((rect.top - containerRect.top) / containerRect.height) * 100 - 15}%`;

        document.querySelector('.satellite-map').appendChild(popup);

        // Animate popup
        popup.style.opacity = '0';
        popup.style.transform = 'translateY(10px)';
        setTimeout(() => {
            popup.style.transition = 'all 0.3s ease';
            popup.style.opacity = '1';
            popup.style.transform = 'translateY(0)';
        }, 10);

        // Remove popup after delay
        setTimeout(() => {
            if (popup.parentNode) {
                popup.style.opacity = '0';
                popup.style.transform = 'translateY(10px)';
                setTimeout(() => popup.remove(), 300);
            }
        }, 3000);
    }

    setupDataVisualizations() {
        // Initialize chart libraries or create custom visualizations
        this.createElevationChart();
        this.createRainfallChart();
        this.createForecastVisualization();
    }

    createElevationChart() {
        const chartContainer = document.querySelector('.line-chart');
        if (!chartContainer) return;

        // Create SVG-based line chart
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('width', '100%');
        svg.setAttribute('height', '100%');
        svg.setAttribute('viewBox', '0 0 200 60');

        // Create gradient
        const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
        const gradient = document.createElementNS('http://www.w3.org/2000/svg', 'linearGradient');
        gradient.setAttribute('id', 'chartGradient');
        gradient.setAttribute('x1', '0%');
        gradient.setAttribute('y1', '0%');
        gradient.setAttribute('x2', '100%');
        gradient.setAttribute('y2', '0%');

        const stop1 = document.createElementNS('http://www.w3.org/2000/svg', 'stop');
        stop1.setAttribute('offset', '0%');
        stop1.setAttribute('stop-color', '#00d4aa');
        stop1.setAttribute('stop-opacity', '0.8');

        const stop2 = document.createElementNS('http://www.w3.org/2000/svg', 'stop');
        stop2.setAttribute('offset', '100%');
        stop2.setAttribute('stop-color', '#00f5c9');
        stop2.setAttribute('stop-opacity', '0.4');

        gradient.appendChild(stop1);
        gradient.appendChild(stop2);
        defs.appendChild(gradient);
        svg.appendChild(defs);

        // Create path
        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        path.setAttribute('d', 'M 0 50 Q 40 30 80 40 T 160 20 T 200 30');
        path.setAttribute('fill', 'none');
        path.setAttribute('stroke', 'url(#chartGradient)');
        path.setAttribute('stroke-width', '2');
        path.setAttribute('stroke-linecap', 'round');

        svg.appendChild(path);
        chartContainer.innerHTML = '';
        chartContainer.appendChild(svg);

        this.chartInstances.elevation = svg;
    }

    createRainfallChart() {
        const barChart = document.querySelector('.bar-chart');
        if (!barChart) return;

        // Animate bars entrance
        const bars = barChart.querySelectorAll('.bar');
        bars.forEach((bar, index) => {
            bar.style.opacity = '0';
            bar.style.transform = 'translateY(20px)';
            setTimeout(() => {
                bar.style.transition = 'all 0.5s cubic-bezier(0.23, 1, 0.32, 1)';
                bar.style.opacity = '1';
                bar.style.transform = 'translateY(0)';
            }, index * 100);
        });
    }

    createForecastVisualization() {
        const forecastDays = document.querySelectorAll('.forecast-day');
        forecastDays.forEach((day, index) => {
            day.style.opacity = '0';
            day.style.transform = 'translateY(15px)';
            setTimeout(() => {
                day.style.transition = 'all 0.4s ease';
                day.style.opacity = '1';
                day.style.transform = 'translateY(0)';
            }, index * 80);
        });
    }

    loadSampleData() {
        // Simulate loading real data
        setTimeout(() => {
            this.animateDataLoading();
        }, 800);
    }

    animateDataLoading() {
        const cards = document.querySelectorAll('.analytics-card');
        cards.forEach((card, index) => {
            card.style.opacity = '0';
            card.style.transform = 'translateY(20px)';
            setTimeout(() => {
                card.style.transition = 'all 0.6s cubic-bezier(0.23, 1, 0.32, 1)';
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            }, index * 150);
        });
    }

    exportRiskReport() {
        // Show export animation
        const exportBtn = document.querySelector('.export-btn');
        const originalText = exportBtn.innerHTML;
        exportBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating Report...';

        // Simulate report generation
        setTimeout(() => {
            exportBtn.innerHTML = originalText;
            this.showNotification('Risk report exported successfully', 'success');
            
            // Trigger download (simulated)
            const link = document.createElement('a');
            link.href = 'data:text/plain;charset=utf-8,Risk Report Generated';
            link.download = 'climate-risk-report.pdf';
            link.click();
        }, 2500);
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
            <span>${message}</span>
        `;

        // Style the notification
        Object.assign(notification.style, {
            position: 'fixed',
            top: '80px',
            right: '20px',
            padding: '16px 24px',
            backgroundColor: type === 'success' ? 'rgba(6, 214, 160, 0.9)' : 
                          type === 'error' ? 'rgba(255, 77, 109, 0.9)' : 
                          'rgba(0, 212, 170, 0.9)',
            color: '#0a192f',
            borderRadius: '12px',
            fontFamily: "'Inter', sans-serif",
            fontSize: '14px',
            fontWeight: '500',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            boxShadow: '0 8px 25px rgba(0, 0, 0, 0.2)',
            backdropFilter: 'blur(10px)',
            zIndex: '1000',
            transform: 'translateX(100%)',
            transition: 'transform 0.3s ease'
        });

        document.body.appendChild(notification);

        // Animate in
        setTimeout(() => {
            notification.style.transform = 'translateX(0)';
        }, 100);

        // Remove after delay
        setTimeout(() => {
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.remove();
                }
            }, 300);
        }, 4000);
    }
}

// Initialize the dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.climateDashboard = new ClimateRiskDashboard();
});

// Global utility functions
window.DashboardUtils = {
    formatCurrency: (value) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(value);
    },

    formatDate: (date) => {
        return new Intl.DateTimeFormat('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        }).format(date);
    },

    capitalize: (string) => {
        return string.charAt(0).toUpperCase() + string.slice(1).toLowerCase();
    }
};