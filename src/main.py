import sys
import numpy as np
import pandas as pd
from PyQt5.QtCore import Qt
from PyQt5 import QtCore


from PyQt5 import QtWidgets
from obspy.clients.fdsn import Client
from obspy import UTCDateTime
import pandas as pd
import matplotlib.pyplot as plt

class EventsWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Events Window")
        self.resize(800, 600)

        # Layouts
        layout = QtWidgets.QVBoxLayout(self)

        # Input fields
        form = QtWidgets.QFormLayout()
        self.txtNetwork = QtWidgets.QLineEdit("USGS")
        self.startDate = QtWidgets.QDateTimeEdit()
        self.startDate.setCalendarPopup(True)
        self.startDate.setDateTime(QtCore.QDateTime.currentDateTime().addDays(-30))
        self.endDate = QtWidgets.QDateTimeEdit()
        self.endDate.setCalendarPopup(True)
        self.endDate.setDateTime(QtCore.QDateTime.currentDateTime())
        self.txtDepth = QtWidgets.QLineEdit("0")

        form.addRow("Network:", self.txtNetwork)
        form.addRow("Start Time:", self.startDate)
        form.addRow("End Time:", self.endDate)
        form.addRow("Minimum Depth (km):", self.txtDepth)

        layout.addLayout(form)

        # Buttons
        btnLayout = QtWidgets.QHBoxLayout()
        self.btnSearch = QtWidgets.QPushButton("Search Events")
        self.btnPlots = QtWidgets.QPushButton("Event Plots")
        btnLayout.addWidget(self.btnSearch)
        btnLayout.addWidget(self.btnPlots)
        layout.addLayout(btnLayout)

        # Table
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Date", "Time", "Magnitude", "Depth_km", "Latitude", "Longitude"]
        )
        layout.addWidget(self.table)

        # Connect actions
        self.btnSearch.clicked.connect(self.search_events)
        self.btnPlots.clicked.connect(self.plot_events)

        # Data holder
        self.df = None

    def search_events(self):
        try:
            client = Client(self.txtNetwork.text())
            start = UTCDateTime(self.startDate.dateTime().toString("yyyy-MM-ddTHH:mm:ss"))
            end = UTCDateTime(self.endDate.dateTime().toString("yyyy-MM-ddTHH:mm:ss"))
            min_depth = float(self.txtDepth.text())

            catalog = client.get_events(starttime=start, endtime=end, minmagnitude=4)

            rows = []
            for event in catalog:
                origin = event.preferred_origin() or event.origins[0]
                magnitude = event.preferred_magnitude() or event.magnitudes[0]
                if origin.depth/1000 >= min_depth:
                    rows.append({
                        "Date": origin.time.strftime("%Y-%m-%d"),
                        "Time": origin.time.strftime("%H:%M:%S"),
                        "Magnitude": magnitude.mag,
                        "Depth_km": round(origin.depth/1000, 2),
                        "Latitude": origin.latitude,
                        "Longitude": origin.longitude
                    })

            self.df = pd.DataFrame(rows)

            # Fill table
            self.table.setRowCount(len(self.df))
            for i, row in self.df.iterrows():
                for j, val in enumerate(row):
                    self.table.setItem(i, j, QtWidgets.QTableWidgetItem(str(val)))

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", str(e))

    def plot_events(self):
        if self.df is None or self.df.empty:
            QtWidgets.QMessageBox.warning(self, "No Data", "Search events first!")
            return

        # Generate plots
        fig, axes = plt.subplots(3, 2, figsize=(12, 10))
        axes = axes.flatten()

        self.df.plot.scatter(x="Latitude", y="Magnitude", ax=axes[0], title="Magnitude vs Latitude")
        self.df.plot.scatter(x="Longitude", y="Magnitude", ax=axes[1], title="Magnitude vs Longitude")
        self.df.plot.scatter(x="Magnitude", y="Depth_km", ax=axes[2], title="Depth vs Magnitude")
        self.df.plot.scatter(x="Latitude", y="Depth_km", ax=axes[3], title="Depth vs Latitude")
        self.df.plot.scatter(x="Longitude", y="Latitude", ax=axes[4], title="Latitude vs Longitude")
        self.df.plot(y="Magnitude", ax=axes[5], title="Event Index vs Magnitude")

        plt.tight_layout()
        plt.show()



from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QVBoxLayout,
    QWidget, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox
)

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
import matplotlib.pyplot as plt

from earthquake import Ui_MainWindow

from obspy.clients.fdsn import Client
from obspy import UTCDateTime, read


# ---------------- PLOTS WINDOW ----------------
class PlotsWindow(QWidget):
    def __init__(self, stream):
        super().__init__()
        self.setWindowTitle("Advanced Plots")
        self.resize(1100, 900)

        layout = QVBoxLayout(self)
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        if stream is None or len(stream) == 0:
            return

        tr = stream[0]
        t = tr.times()
        amp = np.abs(tr.data)

        depth = np.linspace(5, 50, len(amp))
        lat = np.linspace(10, 20, len(amp))
        lon = np.linspace(70, 80, len(amp))
        mag = amp / np.max(amp)

        fig = self.figure
        fig.add_subplot(5,2,1).plot(t, amp); plt.title("Amp vs Time")
        fig.add_subplot(5,2,2).plot(lat, mag); plt.title("Mag vs Lat")
        fig.add_subplot(5,2,3).plot(amp, mag); plt.title("Mag vs Amp")
        fig.add_subplot(5,2,4).plot(depth, mag); plt.title("Depth vs Mag")
        fig.add_subplot(5,2,5).plot(depth, lat); plt.title("Depth vs Lat")
        fig.add_subplot(5,2,6).plot(depth, amp); plt.title("Depth vs Amp")
        fig.add_subplot(5,2,7).plot(lat, amp); plt.title("Lat vs Amp")

        ax8 = fig.add_subplot(5,2,8)
        sc1 = ax8.scatter(lon, lat, c=mag)
        plt.title("Lat vs Lon (Mag)")
        fig.colorbar(sc1, ax=ax8)

        ax9 = fig.add_subplot(5,2,9)
        sc2 = ax9.scatter(lon, lat, c=depth)
        plt.title("Lat vs Lon (Depth)")
        fig.colorbar(sc2, ax=ax9)

        fig.add_subplot(5,2,10).hist(amp, bins=40)
        plt.title("Amplitude Histogram")

        fig.tight_layout()
        self.canvas.draw()


# ---------------- INFO WINDOW ----------------
class InfoWindow(QWidget):
    def __init__(self, stream):
        super().__init__()
        self.setWindowTitle("Information")
        self.resize(700, 500)

        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        layout.addWidget(self.table)

        self.save_btn = QPushButton("Save CSV")
        layout.addWidget(self.save_btn)

        if stream is None or len(stream) == 0:
            return

        tr = stream[0]
        self.stats = {
            "Network": tr.stats.network,
            "Station": tr.stats.station,
            "Channel": tr.stats.channel,
            "Start Time": str(tr.stats.starttime),
            "End Time": str(tr.stats.endtime),
            "Sampling Rate": tr.stats.sampling_rate,
            "Total Points": tr.stats.npts,
            "Duration (sec)": tr.stats.npts / tr.stats.sampling_rate,
            "Max Amplitude": np.max(tr.data),
            "Min Amplitude": np.min(tr.data),
            "Mean Amplitude": np.mean(tr.data),
            "Std Dev": np.std(tr.data),
            "RMS": np.sqrt(np.mean(tr.data**2)),
            "Peak-to-Peak": np.ptp(tr.data)
        }

        self.table.setRowCount(len(self.stats))
        self.table.setColumnCount(2)

        for i, (k, v) in enumerate(self.stats.items()):
            self.table.setItem(i, 0, QTableWidgetItem(k))
            self.table.setItem(i, 1, QTableWidgetItem(str(v)))

        self.save_btn.clicked.connect(self.save_csv)

    def save_csv(self):
        df = pd.DataFrame(self.stats.items(), columns=["Parameter", "Value"])
        file, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if file:
            df.to_csv(file, index=False)


# ---------------- MAIN APP ----------------
from PyQt5.QtWidgets import QAction, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QSizePolicy


class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.btnIRISSubmit.setStyleSheet("""
        QPushButton{
            background-color:#013A63;
            color:white;
            border:none;
            border-radius:4px;
            font:bold 10pt 'Segoe UI';
            padding:5px;
        }

        QPushButton:hover{
            background-color:#013A63;
        }

        QPushButton:pressed{
            background-color:#013A63;
        }
        """)
    
    # ================= ALL GENERATE + BROWSE BUTTONS BLUE =================

        # IRIS Generate Waveform
        self.ui.btnIRISSubmit.setStyleSheet("""
        QPushButton{
            background-color:#013A63;
            color:white;
            border:none;
            border-radius:4px;
            font:bold 10pt 'Segoe UI';
            padding:5px;
        }

        QPushButton:hover{
            background-color:#013A63;
        }

        QPushButton:pressed{
            background-color:#013A63;
        }
        """)

        # Upload Generate Waveform
        self.ui.btnUploadSubmit.setStyleSheet("""
        QPushButton{
            background-color:#013A63;
            color:white;
            border:none;
            border-radius:4px;
            font:bold 10pt 'Segoe UI';
            padding:5px;
        }

        QPushButton:hover{
            background-color:#013A63;
        }

        QPushButton:pressed{
            background-color:#013A63;
        }
        """)

        # Browse Button (also BLUE like others)
        self.ui.btnBrowse.setStyleSheet("""
        QPushButton{
            background-color:#013A63;
            color:white;
            border:none;
            border-radius:4px;
            font:bold 10pt 'Segoe UI';
            padding:5px;
        }

        QPushButton:hover{
            background-color:#013A63;
        }

        QPushButton:pressed{
            background-color:#013A63;
        }
        """)
        

        

        # Point Information box
        
        # --- Apply Modern Styles ---
        # --- Apply Professional Styles ---
# --- Apply Professional Styles ---
        from PyQt5.QtCore import Qt

# --- Afrom PyQt5.QtCore import Qt
        from PyQt5.QtWidgets import QSizePolicy

# --- Apply Professional Styles ---
        from PyQt5.QtCore import Qt
        from PyQt5.QtWidgets import QSizePolicy

        # --- Apply Premium Professional Styles ---
        from PyQt5.QtCore import Qt
        from PyQt5.QtWidgets import QSizePolicy

# --- Apply Professional Blue Theme ---
        from PyQt5.QtCore import Qt
        from PyQt5.QtWidgets import QSizePolicy

        # --- Apply Professional Blue Theme ---
        
        self.setStyleSheet("""
                QMainWindow{
                    background:qlineargradient(
                        x1:0,y1:0,x2:1,y2:1,
                        stop:0 #1e3c72,
                        stop:1 #8aa7d6
                    );
                }

                /* ================= LEFT PANEL ================= */
                QWidget#widget{
                    background:#e9eef5;
                    border:1px solid #c7cdd6;
                    border-radius:4px;
                }

                /* ================= GROUP BOX (POINT INFO) ================= */
                QGroupBox{
                    background:#e9eef5;
                    border:1px solid #c7cdd6;
                    border-radius:4px;
                    font:bold 11pt "Segoe UI";
                    color:#0b3b91;
                }

                QGroupBox::title{
                    color:#0b3b91;
                }

                /* ================= GRAPH AREA ================= */
                QFrame#graphFrame{
                    background:white;
                    border:2px solid #c7cdd6;
                }

                /* ================= LABELS ================= */
                QLabel{
                    color:#1a1a1a;
                    font:10pt "Segoe UI";
                }

                /* ================= LINE EDIT ================= */
                QLineEdit{
                    background:white;
                    border:1px solid #c0c0c0;
                    border-radius:3px;
                    padding:3px;
                }

                /* ================= RADIO BUTTON ================= */
                QRadioButton{
                    color:#1a1a1a;
                    font:10pt "Segoe UI";
                }

                /* ================= MENU BAR ================= */
                QMenuBar{
                    background:#1e3c72;
                    color:white;
                }

                QMenuBar::item:selected{
                    background:#4a7bd1;
                }

                /* ================= MENU ================= */
                QMenu{
                    background:white;
                    border:1px solid #c7c7c7;
                }

                QMenu::item:selected{
                    background:#1d5fd0;
                    color:white;
                }

                /* ================= ALL BUTTONS ================= */
                QPushButton{
                    background-color:#013A63;
                    color:white;
                    border:none;
                    border-radius:4px;
                    font:bold 10pt "Segoe UI";
                }

                QPushButton:hover{
                    background-color:#013A63;
                }

                QPushButton:pressed{
                    background-color:#013A63;
                }
                """)
        
        # Make Browse button white background


# Make Generate Waveform button white background
        
        # --- Window and waveform responsiveness ---
        self.setMinimumSize(1400, 850)
        self.showMaximized()
        self.setGeometry(100, 100, 1500, 950)
        self.setWindowState(Qt.WindowMaximized)

        self.ui.graphFrame.setStyleSheet("""
        QFrame{
            background-color: white;
            border: 2px solid #c7c7c7;
            border-radius: 2px;
        }
        """)

        self.ui.graphFrame.setMinimumSize(1000, 650)
        self.ui.graphFrame.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )
        self.ui.graphFrame.setStyleSheet("""
            QFrame{
                background-color:white;
                border:1px solid #bfc7d1;
            }
            """)
        
        

        


        # --- Ensure About action is inside About menu ---
        if not hasattr(self.ui, "actionAbout"):
            self.ui.actionAbout = QAction("About", self)
        self.ui.menuAbout.addAction(self.ui.actionAbout)
        self.ui.actionAbout.triggered.connect(self.show_about)

        # --- Ensure Developers action is inside Developers menu ---
        if not hasattr(self.ui, "actionDevelopers"):
            self.ui.actionDevelopers = QAction("Developers", self)
        self.ui.menuDevelopers.addAction(self.ui.actionDevelopers)
        self.ui.actionDevelopers.triggered.connect(self.show_developers)

        # --- Ensure Help action exists ---
        if not hasattr(self.ui, "actionHelp"):
                self.ui.actionHelp = QAction("Help", self)
        self.ui.menuHelp.addAction(self.ui.actionHelp)
        self.ui.actionHelp.triggered.connect(self.show_help)

        # Button connections (unchanged)
        self.ui.btnNext.clicked.connect(self.on_next)
        self.ui.btnPrev.clicked.connect(self.on_previous)
        self.ui.btnIRISSubmit.clicked.connect(self.get_iris_data)
        self.ui.btnUploadSubmit.clicked.connect(self.load_file)
        self.ui.btnBrowse.clicked.connect(self.browse_file)
        self.ui.btnPlots.clicked.connect(self.open_plots_window)
        self.ui.btnInfo.clicked.connect(self.open_info_window)
        self.ui.btnSavePNG.clicked.connect(self.save_graph)
        self.ui.btnReset.clicked.connect(self.reset_graph)

        # Menu actions (unchanged)
        self.ui.actionOpen.triggered.connect(self.browse_file)
        self.ui.actionSave.triggered.connect(self.save_graph)
        self.ui.actionExit.triggered.connect(self.close)
        # --- Connect Events menu ---
        self.ui.actionOpenEvents.triggered.connect(self.open_events_window)


        # Client setup
        self.client = Client("IRIS")

        # Graph setup (unchanged)
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)
        layout = QVBoxLayout(self.ui.graphFrame)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        # Click event
        self.canvas.mpl_connect("button_press_event", self.on_click)

        # Radio buttons
        self.ui.radioIRIS.toggled.connect(self.switch_page)
        self.ui.radioUpload.toggled.connect(self.switch_page)

        # State
        self.current_stream = None
        self.current_start = None
        self.duration = 0
        self.window_size = 3600  # 1 hour window

    # --- Separate methods for dialogs ---
    def show_about(self):
        QMessageBox.information(
            self,
            "About",
            "Earthquake Waveform Analysis System\n\n"
            "This application allows users to fetch, upload, and analyze seismic waveform data. "
            "It provides visualization of vertical, north-south, and east-west components, "
            "advanced plots, and statistical information for deeper insights."
        )

    def show_developers(self):
        QMessageBox.information(
            self,
            "Developer Information",
            "Developer:\n"
            "Sravani Mailaram\n\n"
            
            
            
            "Mentor:\n"
            "Pavan Kumar Vengala\n"
           
        )

    def show_help(self):
        QMessageBox.information(
            self,
            "Help",
            "How to Use:\n\n"
            "1. Choose IRIS or Upload mode using radio buttons.\n"
            "2. Enter network, station, location, and channel details (IRIS mode).\n"
            "3. Or upload a local seismic file (Upload mode).\n"
            "4. Use Next/Previous buttons to navigate waveform windows.\n"
            "5. Click Plots for advanced visualizations.\n"
            "6. Click Info for statistical details and CSV export.\n"
            "7. Save graphs as PNG or reset to original view.\n\n"
            "Tip: Click on the waveform to inspect amplitude, time, and channel details interactively."
        )

       

    # ---------------- CLICK INFO ----------------
    def on_click(self, event):
        if event.xdata is None or event.ydata is None:
            return
        t = round(event.xdata, 3)
        amp = round(event.ydata, 3)
        channel = "Unknown"
        if event.inaxes:
            title = event.inaxes.get_title()
            if "Vertical" in title: channel = "Z"
            elif "Channel 1" in title: channel = "N"
            elif "Channel 2" in title: channel = "E"
        self.ui.lblTime.setText(f"Time: {t} sec")
        self.ui.lblAmplitude.setText(f"Amp: {amp}")
        self.ui.lblChannel.setText(f"Channel: {channel}")
        event.inaxes.plot(t, amp, 'ro')
        self.canvas.draw()

    # ---------------- PAGE SWITCH ----------------
    def switch_page(self):
        if self.ui.radioIRIS.isChecked():
            self.ui.stackedWidget.setCurrentWidget(self.ui.pageIRIS)
        else:
            self.ui.stackedWidget.setCurrentWidget(self.ui.pageUpload)

    #    # ---------------- IRIS DATA ----------------
    def get_iris_data(self):
        try:
            net = self.ui.txtNetwork.text()
            sta = self.ui.txtStation.text()
            loc = self.ui.txtLocation.text() or "*"
            cha = "BHZ,BH1,BH2"

            date = self.ui.dateEdit.date().toString("yyyy-MM-dd")
            h = self.ui.txtStartHour.text() or "00"
            m = self.ui.txtStartMinute.text() or "00"
            s = self.ui.txtStartSecond.text() or "00"
            self.duration = int(self.ui.txtDuration.text() or 60)

            start = UTCDateTime(f"{date}T{h}:{m}:{s}")
            self.current_start = start

            end = start + self.duration
            st = self.client.get_waveforms(net, sta, loc, cha, start, end)

            self.process_and_plot(st)

        except Exception as e:
            print("IRIS ERROR:", e)

    # ---------------- NAVIGATION ----------------
    def on_next(self):
        if self.current_start:
            # Move forward by 1 hour
            self.current_start += 3600
            # Increase duration by 1 hour
            self.duration += 3600
            # Reload data for new window
            self.reload_data()

    def on_previous(self):
        if self.current_start:
            # Move backward by 1 hour
            self.current_start -= 3600
            if self.current_start < self.current_stream[0].stats.starttime:
                self.current_start = self.current_stream[0].stats.starttime
            # Decrease duration by 1 hour (minimum 1 hour)
            self.duration = max(3600, self.duration - 3600)
            # Reload data for new window
            self.reload_data()

    def reload_data(self):
        try:
            net = self.ui.txtNetwork.text().strip() or "*"
            sta = self.ui.txtStation.text().strip() or "*"
            loc = self.ui.txtLocation.text().strip() or "*"
            cha = "BHZ,BH1,BH2"

            start = self.current_start
            end = start + self.duration

            st = self.client.get_waveforms(net, sta, loc, cha, start, end)
            self.process_and_plot(st)

        except Exception as e:
            print("NAV ERROR:", e)

    # ---------------- FILE ----------------
    def browse_file(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select File")
        self.ui.txtFile.setText(file)

    def load_file(self):
        try:
            st = read(self.ui.txtFile.text())
            st.detrend("linear")
            st.normalize()

            h = int(self.ui.txtUploadStartHour.text() or 0)
            m = int(self.ui.txtUploadStartMinute.text() or 0)
            s = int(self.ui.txtUploadStartSecond.text() or 0)
            self.duration = int(self.ui.txtUploadDuration.text() or 60)

            tr0 = st[0]
            offset = (h * 3600) + (m * 60) + s
            self.current_start = tr0.stats.starttime + offset

            self.process_and_plot(st)

        except Exception as e:
            print("FILE ERROR:", e)

    def generate_waveform(self):
        try:
            file_path = self.ui.txtFile.text()
            st = read(file_path)

            h = int(self.ui.txtStartHour.text() or 0)
            m = int(self.ui.txtStartMinute.text() or 0)
            s = int(self.ui.txtStartSecond.text() or 0)
            self.duration = int(self.ui.txtDuration.text() or 60)

            tr0 = st[0]
            self.current_start = tr0.stats.starttime + (h*3600 + m*60 + s)

            self.process_and_plot(st)

        except Exception as e:
            print("GENERATE ERROR:", e)

    # ---------------- PLOT ----------------
    def process_and_plot(self, st):
        if self.current_start is None:
            return

        self.current_stream = st.copy()
        self.figure.clear()

        ax1 = self.figure.add_subplot(311)
        ax2 = self.figure.add_subplot(312)
        ax3 = self.figure.add_subplot(313)

        start_time = self.current_start
        end_time = start_time + self.duration

        tr_z, tr_n, tr_e = None, None, None
        for tr in st:
            ch = tr.stats.channel.upper()
            if ch.endswith("Z"):
                tr_z = tr
            elif ch.endswith("N") or ch.endswith("1"):
                tr_n = tr
            elif ch.endswith("E") or ch.endswith("2"):
                tr_e = tr

        def draw_trace(ax, tr, title):
            if tr is None:
                ax.set_title(title + " (No Data)")
                return
            tr_cut = tr.slice(start_time, end_time)
            if len(tr_cut.data) == 0:
                ax.set_title(title + " (No Data)")
                return
            t = np.arange(len(tr_cut.data)) / tr_cut.stats.sampling_rate
            ax.plot(t, tr_cut.data, color="red")
            ax.set_title(title)
            ax.set_xlabel("Time (seconds)")
            ax.set_ylabel("Amplitude")
            ax.grid(True)

        draw_trace(ax1, tr_z, "Vertical (Z)")
        draw_trace(ax2, tr_n, "North-South (N)")
        draw_trace(ax3, tr_e, "East-West (E)")

        self.figure.tight_layout()
        self.canvas.draw()

    # ---------------- EXTRA BUTTONS ----------------
    def save_graph(self):
        file, _ = QFileDialog.getSaveFileName(self, "Save Graph", "", "PNG Files (*.png)")
        if file:
            self.figure.savefig(file)

    def reset_graph(self):
        if self.current_stream:
            self.current_start = self.current_stream[0].stats.starttime
            self.process_and_plot(self.current_stream)

    # --- Connect Events menu ---



    # ---------------- WINDOWS ----------------
    def open_plots_window(self):
        if self.current_stream:
            self.plot_window = PlotsWindow(self.current_stream)
            self.plot_window.show()

    def open_info_window(self):
        if self.current_stream:
            self.info_window = InfoWindow(self.current_stream)
            self.info_window.show()

    def open_events_window(self):
        self.events_window = EventsWindow()
        self.events_window.show()



# ---------------- RUN ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec_())
