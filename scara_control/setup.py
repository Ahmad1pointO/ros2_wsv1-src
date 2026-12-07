from setuptools import find_packages, setup

package_name = 'scara_control'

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
    maintainer='user',
    maintainer_email='mrjavdahmad789@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    # entry_points={
    #     'console_scripts': [
    #         'pick_and_place = scara_control.pick_and_place_client:main',
    #     ],
    # },
    # entry_points={
    #     'console_scripts': [
    #         'pick_and_place = scara_control.pick_and_place_client:main',
    #         'cartesian_pick_and_place = scara_control.cartesian_pick_and_place:main',
    #     ],
    # },

    entry_points={
        'console_scripts': [
            'pick_and_place = scara_control.pick_and_place_client:main',
            'cartesian_pick_and_place = scara_control.cartesian_pick_and_place:main',
            'interactive_scara = scara_control.interactive_cartesian_scara:main',
        ],
    },


)
