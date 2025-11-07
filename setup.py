from setuptools import find_packages, setup
 
package_name = 'turtlesim_pde4430'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='aman',
    maintainer_email='amanrox97@gmail.com',
    description='Turtlesim exercises for PDE4430 Mobile Robotics Formative Assessment',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'straight_mover = turtlesim_pde4430.straight_mover:main',
            'circle_mover = turtlesim_pde4430.circle_mover:main',
            'figure8_mover = turtlesim_pde4430.figure8_mover:main',
            'roomba_mover = turtlesim_pde4430.roomba_mover:main',
            'speed_setter = turtlesim_pde4430.speed_setter:main',
        ],
    },
)
