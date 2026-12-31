// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Payer {
    mapping(address => uint256) public owed;

    function pay(address to) external {
        uint256 amount = owed[to];
        owed[to] = 0;
        (bool ok, ) = to.call{value: amount}("");
        ok;
    }
}
