// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Payer {
    function pay(address to, uint256 amount) external {
        (bool ok, ) = to.call{value: amount}("");
        require(ok, "transfer failed");
    }
}
