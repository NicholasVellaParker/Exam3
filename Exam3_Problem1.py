
import sys

from PyQt5.QtGui import QDoubleValidator
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QGroupBox, QFormLayout, QLineEdit, QVBoxLayout, QPushButton
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import numpy as np
from scipy.integrate import solve_ivp, quad


class MainWindow(QMainWindow):
    "The VIEW" # I resused my GUI building code from previous assignments
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Engine Sizing Tool")
        self.setGeometry(600, 200, 800, 600)  # I liked this sizing

        # Step 2 ADD THE WIDGETS
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        input_group = QGroupBox("Parameters")
        input_layout = QFormLayout()
        self.Weight_edit = QLineEdit("56000")  # inputting initial values
        self.S_edit = QLineEdit("1000")
        self.CL_edit = QLineEdit("2.5")
        self.CD_edit = QLineEdit("0.0279")
        self.rho_edit = QLineEdit("0.002377")
        self.gc_edit = QLineEdit("32.2")
        self.Thrust_edit = QLineEdit("13000")

        input_layout.addRow("Weight", self.Weight_edit)
        input_layout.addRow("S", self.S_edit)
        input_layout.addRow("CL", self.CL_edit)
        input_layout.addRow("CD", self.CD_edit)
        input_layout.addRow("rho", self.rho_edit)
        input_layout.addRow("gc", self.gc_edit)
        input_layout.addRow("Thrust", self.Thrust_edit)
        input_group.setLayout(input_layout)

        # Add the simulate button
        self.simulate_btn = QPushButton("Simulate")
        self.simulate_btn.clicked.connect(self.run_simulation)
        input_layout.addRow(self.simulate_btn)

        # ADD PLACE FOR A GRAPH
        plot_group = QGroupBox("TakeOff Distance VS Thrust")
        plot_layout = QVBoxLayout()
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)
        plot_layout.addWidget(self.toolbar)
        plot_layout.addWidget(self.canvas)
        plot_group.setLayout(plot_layout)

        main_layout = QVBoxLayout()
        main_layout.addWidget(input_group)
        main_layout.addWidget(plot_group)
        central_widget.setLayout(main_layout)


    # Return Widgets so controller can interact with them
    def get_widgets(self):
        return { 'Weight': self.Weight_edit, 'S': self.S_edit, 'CL': self.CL_edit, 'CD': self.CD_edit,'rho': self.rho_edit,'gc': self.gc_edit,'Thrust': self.Thrust_edit,'simulate_btn': self.simulate_btn,'figure': self.figure,'canvas': self.canvas}

    "The MODEL" #This math logic was the easiest to write
    @staticmethod   #Claude said to put this infront of each of these when it wasnt running correctly, im not really sure what is going on with it
    def V_stall(Weight, rho, S, CL):
        return np.sqrt((2*Weight)/(rho*S*CL))

    @staticmethod
    def V_TO(V_stall):
        return 1.2*V_stall

    @staticmethod
    def A(gc, Thrust, Weight):
        return gc*(Thrust/Weight)

    @staticmethod
    def B(gc, Weight, rho, S, CD):
        return (gc/Weight)*(0.5*rho*S*CD)

    @staticmethod
    def S_TO(V_TO, A, B):  #Chatgpt helped with the integral code because i was unsure how to bring in the new uncalled variable 'v'
        def integrand(v):
            return v/(A-B*v**2)
        result, _ = quad(integrand, 0, V_TO)
        return result

    "The Controller" #This was the most difficult and where i really leaned on AI assistance
    def run_simulation(self):
        Weight = float(self.Weight_edit.text())
        S = float(self.S_edit.text())
        CL = float(self.CL_edit.text())
        CD = float(self.CD_edit.text())
        rho = float(self.rho_edit.text())
        gc = float(self.gc_edit.text())
        Thrust = float(self.Thrust_edit.text())

        Weight_heavy = Weight + 10000
        Weight_light = Weight - 10000

        self.update_graph(Weight, Weight_heavy, Weight_light, S, CL, CD, rho, gc, Thrust)

    def update_graph(self, Weight, Weight_heavy, Weight_light, S, CL, CD, rho, gc, Thrust_input): #This was the hardest part and needed Claude to help write and debug
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        thrust_values = np.linspace(1000, 30000, 50)  # Starting at values less than 1000 causes graphing problems and integration warnings. I dont know why as i followed the formulas exactly

        S_TO_base = [
            self.S_TO(self.V_TO(self.V_stall(Weight, rho, S, CL)),
                      self.A(gc, t, Weight),
                      self.B(gc, Weight, rho, S, CD))
            for t in thrust_values
        ]
        S_TO_heavy = [
            self.S_TO(self.V_TO(self.V_stall(Weight_heavy, rho, S, CL)),
                      self.A(gc, t, Weight_heavy),
                      self.B(gc, Weight_heavy, rho, S, CD))
            for t in thrust_values
        ]
        S_TO_light = [
            self.S_TO(self.V_TO(self.V_stall(Weight_light, rho, S, CL)),
                      self.A(gc, t, Weight_light),
                      self.B(gc, Weight_light, rho, S, CD))
            for t in thrust_values
        ]

        ax.plot(thrust_values, S_TO_base, label=f"Weight = {Weight} lbs")
        ax.plot(thrust_values, S_TO_heavy, label=f"Weight = {Weight_heavy} lbs")
        ax.plot(thrust_values, S_TO_light, label=f"Weight = {Weight_light} lbs")

        idx = np.argmin(np.abs(thrust_values - Thrust_input))
        ax.scatter(Thrust_input, S_TO_base[idx], color='red', zorder=5,
                   label=f"Input Thrust = {Thrust_input:.0f} lbf", marker='o')

        ax.set_xlabel("Thrust (lbf)")
        ax.set_ylabel("Takeoff Distance (ft)")
        ax.set_title("Takeoff Distance vs Thrust for Different Weights")
        ax.legend()
        self.canvas.draw()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())



